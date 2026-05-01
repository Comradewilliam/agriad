import logging
from datetime import datetime, timedelta

import requests
from celery import shared_task
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

from farmers.models import Farmer
from messaging.tasks import send_sms_task
from .models import WeatherAlert, WeatherRule

logger = logging.getLogger(__name__)

FORECAST_URL = 'https://api.openweathermap.org/data/2.5/forecast'
FORECAST_WINDOW_HOURS = 24
FORECAST_CACHE_SECONDS = 20 * 60
ALERT_DEDUPE_HOURS = 24


def farmer_coordinates(farmer):
    if farmer.latitude is not None and farmer.longitude is not None:
        return farmer.latitude, farmer.longitude
    if farmer.ward and farmer.ward.latitude is not None and farmer.ward.longitude is not None:
        return farmer.ward.latitude, farmer.ward.longitude
    return None


def location_key(latitude, longitude):
    return round(float(latitude), 3), round(float(longitude), 3)


def fetch_forecast(latitude, longitude):
    cache_key = f'openweather:forecast:{location_key(latitude, longitude)[0]}:{location_key(latitude, longitude)[1]}'
    cached = cache.get(cache_key)
    if cached:
        return cached

    response = requests.get(
        FORECAST_URL,
        params={
            'lat': latitude,
            'lon': longitude,
            'appid': settings.OPENWEATHER_API_KEY,
            'units': 'metric',
        },
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()
    cache.set(cache_key, data, FORECAST_CACHE_SECONDS)
    return data


def summarize_forecast(data, now=None):
    now = now or timezone.now()
    window_end = now + timedelta(hours=FORECAST_WINDOW_HOURS)
    entries = []

    for item in data.get('list', []):
        timestamp = item.get('dt')
        if timestamp:
            forecast_time = datetime.fromtimestamp(timestamp, tz=timezone.get_current_timezone())
            if forecast_time > window_end:
                continue
        entries.append(item)

    if not entries:
        entries = data.get('list', [])[:8]

    temperatures = [entry.get('main', {}).get('temp') for entry in entries if entry.get('main', {}).get('temp') is not None]
    humidities = [entry.get('main', {}).get('humidity') for entry in entries if entry.get('main', {}).get('humidity') is not None]
    wind_speeds = [entry.get('wind', {}).get('speed') for entry in entries if entry.get('wind', {}).get('speed') is not None]
    rain_total = sum(float(entry.get('rain', {}).get('3h', 0) or 0) for entry in entries)
    conditions = [
        weather.get('main', '').lower()
        for entry in entries
        for weather in entry.get('weather', [])
        if weather.get('main')
    ]
    descriptions = [
        weather.get('description', '').lower()
        for entry in entries
        for weather in entry.get('weather', [])
        if weather.get('description')
    ]

    return {
        'max_temp': max(temperatures) if temperatures else None,
        'min_temp': min(temperatures) if temperatures else None,
        'avg_humidity': sum(humidities) / len(humidities) if humidities else None,
        'max_humidity': max(humidities) if humidities else None,
        'max_wind_speed': max(wind_speeds) if wind_speeds else None,
        'rain_24h': rain_total,
        'conditions': conditions,
        'descriptions': descriptions,
        'condition_text': ' '.join(conditions + descriptions),
        'raw_sample': entries[:2],
    }


def metric_for_rule(rule, summary):
    if rule.operator == 'contains':
        return summary.get('condition_text', '')

    metric_map = {
        'heat': 'max_temp',
        'frost': 'min_temp',
        'humidity': 'max_humidity',
        'wind': 'max_wind_speed',
        'storms': 'max_wind_speed',
        'rain': 'rain_24h',
        'drought': 'rain_24h',
    }
    return summary.get(metric_map.get(rule.weather_condition))


def rule_matches(rule, summary):
    metric = metric_for_rule(rule, summary)

    if rule.operator == 'contains':
        return bool(rule.threshold_string and rule.threshold_string.lower() in str(metric).lower())

    if metric is None or rule.threshold_value is None:
        return False

    if rule.operator == '>':
        return metric > rule.threshold_value
    if rule.operator == '<':
        return metric < rule.threshold_value
    if rule.operator == '==':
        return metric == rule.threshold_value
    return False


def farmer_matches_rule(farmer, rule):
    if not rule.crop_id:
        return True
    crop_ids = {crop.id for crop in farmer.crops.all()}
    return rule.crop_id in crop_ids


def render_alert_message(rule, farmer, summary):
    crop_name = rule.crop.name if rule.crop else ''
    context = {
        'farmer_name': farmer.full_name,
        'ward': farmer.ward.name if farmer.ward else '',
        'village': farmer.village.name if farmer.village else '',
        'crop': crop_name,
        'max_temp': summary.get('max_temp'),
        'min_temp': summary.get('min_temp'),
        'rain_24h': summary.get('rain_24h'),
        'max_wind_speed': summary.get('max_wind_speed'),
        'max_humidity': summary.get('max_humidity'),
        'condition': ', '.join(summary.get('conditions', [])[:3]),
    }
    try:
        return rule.message_template.format(**context)
    except (KeyError, ValueError):
        return rule.message_template.replace('{farmer_name}', farmer.full_name)


def alert_already_sent(farmer, rule):
    cutoff = timezone.now() - timedelta(hours=ALERT_DEDUPE_HOURS)
    return WeatherAlert.objects.filter(
        farmer=farmer,
        rule=rule,
        crop=rule.crop,
        sent_timestamp__gte=cutoff,
    ).exists()


@shared_task
def evaluate_weather_rules_task():
    """
    Fetches one 24-hour forecast per coordinate group and sends crop/location-aware alerts.
    """
    if not settings.OPENWEATHER_API_KEY or settings.OPENWEATHER_API_KEY == 'your_openweather_api_key':
        logger.info('Skipping weather fetch because OPENWEATHER_API_KEY is not configured.')
        return {'status': 'skipped', 'reason': 'missing_api_key'}

    rules = list(WeatherRule.objects.select_related('crop'))
    if not rules:
        return {'status': 'skipped', 'reason': 'no_rules'}

    farmers = (
        Farmer.objects.select_related('ward', 'village')
        .prefetch_related('crops')
        .filter(phone__isnull=False)
    )

    groups = {}
    skipped_without_location = 0
    for farmer in farmers:
        coordinates = farmer_coordinates(farmer)
        if not coordinates:
            skipped_without_location += 1
            continue
        groups.setdefault(location_key(*coordinates), []).append(farmer)

    sent_count = 0
    for coordinates, grouped_farmers in groups.items():
        latitude, longitude = coordinates
        try:
            forecast = fetch_forecast(latitude, longitude)
            summary = summarize_forecast(forecast)
        except requests.RequestException:
            logger.exception('OpenWeather fetch failed for coordinates %s,%s', latitude, longitude)
            continue
        except (TypeError, ValueError, KeyError):
            logger.exception('OpenWeather response could not be parsed for coordinates %s,%s', latitude, longitude)
            continue

        for rule in rules:
            if not rule_matches(rule, summary):
                continue

            for farmer in grouped_farmers:
                if not farmer_matches_rule(farmer, rule) or alert_already_sent(farmer, rule):
                    continue

                message = render_alert_message(rule, farmer, summary)
                WeatherAlert.objects.create(
                    farmer=farmer,
                    rule=rule,
                    crop=rule.crop,
                    alert_type=rule.weather_condition,
                    message=message,
                    weather_data={'summary': summary, 'coordinates': {'lat': latitude, 'lon': longitude}},
                )
                send_sms_task.delay([farmer.phone], message)
                sent_count += 1

    return {
        'status': 'ok',
        'locations_checked': len(groups),
        'farmers_without_location': skipped_without_location,
        'alerts_sent': sent_count,
    }
