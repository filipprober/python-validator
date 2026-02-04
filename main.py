import re

class Rule:
    custom_rules = {}

    @classmethod
    def register(cls, rule_name, rule_message, callback):
        ValidationMessage.register(rule_name, rule_message)

        cls.custom_rules[rule_name] = callback

class ValidationRule:
    @classmethod
    def get_all(cls):
        return { sub.name: sub() for sub in cls.__subclasses__() }

class StringRule(ValidationRule):
    name = "string"

    def passes(self, value, param):
        if isinstance(value, str):
            return True

        return {}

    def message():
        return "The :field must be a string."

class MaxRule(ValidationRule):
    name = "max"

    def passes(self, value, param):
        if value is None: return True

        if len(str(value)) <= int(param):
            return True

        return { "max": int(param) }

    def message():
        return "The :field must be less than :max characters long."

class RequiredRule(ValidationRule):
    name = "required"

    def passes(self, value, param):
        if value is not None and str(value).strip() != "":
            return True

        return {}

    def message():
        return "The :field field is required."

class ValidationMessage:
    messages = {
        "string": "The :field must be a string.",
        "max": "The :field must be less than :max characters long.",
        "required": "The :field field is required."
    }

    @classmethod
    def make(cls, rule, params):
        message = cls.messages.get(rule, "Unknown rule.")

        for key, value in params.items():
            placeholder = f":{key}"
            message = message.replace(placeholder, str(value))

        return message

    @classmethod
    def register(cls, rule_name, rule_message):
        cls.messages[rule_name] = rule_message

class Validator:
    @staticmethod
    def make(data, rules):
        return Validator(data, rules)

    def __init__(self, data, rules):
        self._errors = {}
        self._data = data
        self._rules = rules

        self._available_rules = ValidationRule.get_all()
        self._validate()

    def _validate(self):
        for field, rules_string in self._rules.items():
            value = self._data.get(field)
            rules_list = rules_string.split('|')

            for rule in rules_list:
                rule_parts = rule.split(':')
                rule_name = rule_parts[0]
                rule_param = rule_parts[1] if len(rule_parts) > 1 else None

                method_name = f"_validate_{rule_name}"

                result = None

                if rule_name in self._available_rules:
                    result = self._available_rules[rule_name].passes(value, rule_param)
                elif rule_name in Rule.custom_rules:
                    result = Rule.custom_rules[rule_name](value, rule_param)

                if isinstance(result, dict):
                    self._errors[field] = ValidationMessage.make(rule_name, {"field": field} | result)

    def passes(self):
        return len(self._errors) == 0

    def failed(self):
        return not self.passes()

    def errors(self):
        return self._errors

def main():
    email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'

    Rule.register(
        "email",
        "The :field must be a valid email.",
        lambda value, rule_param: True if re.match(email_regex, str(value)) else {}
    )

    data = {
        "email": "filip.prober@condition.at"
    }

    validation = Validator.make(data, {
        "email": "required|string|max:255|email"
    })

    if validation.failed():
        print(validation.errors())

if __name__ == "__main__":
    main()

