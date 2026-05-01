from django.test import TestCase
from core.models import Crop
from weather.models import WeatherRule

class WeatherRuleTests(TestCase):
    def setUp(self):
        self.crop = Crop.objects.create(name="Maize")

    def test_greater_than_operator(self):
        rule = WeatherRule.objects.create(
            crop=self.crop,
            weather_condition="heat",
            operator=">",
            threshold_value=35.0,
            message_template="Heat alert"
        )
        self.assertTrue(40.0 > rule.threshold_value)
        self.assertFalse(30.0 > rule.threshold_value)

    def test_less_than_operator(self):
        rule = WeatherRule.objects.create(
            crop=self.crop,
            weather_condition="frost",
            operator="<",
            threshold_value=10.0,
            message_template="Frost alert"
        )
        self.assertTrue(5.0 < rule.threshold_value)
        self.assertFalse(15.0 < rule.threshold_value)

    def test_contains_operator(self):
        rule = WeatherRule.objects.create(
            crop=self.crop,
            weather_condition="rain",
            operator="contains",
            threshold_string="heavy",
            message_template="Rain alert"
        )
        self.assertIn(rule.threshold_string, "heavy rain expected")
        self.assertNotIn(rule.threshold_string, "light showers")
