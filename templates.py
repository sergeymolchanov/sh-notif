import json

from dataclasses import dataclass

@dataclass
class MessageTemplate:
    topic: list[str]
    topic_match_idx: list[int]
    message: str
    has_condition: bool
    condition_dict: dict[str, str]
    variables_dict: dict[str, int]

class MessageTemplates:
    templates = []
    def __init__(self):
        with open("conf/notification.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        for channel in data["channels"]:
            self.parse_template(channel)

    def parse_template(self, channel):
        if not "notificationMessage" in channel:
            return

        topic = MessageTemplates.parse_topic(channel["topic"])
        notification_message = channel["notificationMessage"]

        condition_start = notification_message.find("[")
        condition_end = notification_message.find("]")
        condition_dict = {}

        has_condition = condition_start != -1 and condition_end != -1 and condition_end > condition_start

        if has_condition:
            condition_text = notification_message[condition_start+1:condition_end]
            notification_message = notification_message[:condition_start] + "{value}" + notification_message[condition_end+1:]
            for condition_item in condition_text.split(","):
                condition_item_eq_idx = condition_item.find("=")
                condition_dict[condition_item[:condition_item_eq_idx]] = condition_item[condition_item_eq_idx+1:]

        topic_match_idx = []
        variables_dict = {}
        for i in range(len(topic)):
            topic_element = topic[i]
            if topic_element[0] == "{" and topic_element[-1] == "}":
                variables_dict[topic_element[1:-1]] = i
            else:
                topic_match_idx.append(i)


        self.templates.append(MessageTemplate(topic, topic_match_idx, notification_message, has_condition, condition_dict, variables_dict))

    @staticmethod
    def is_matched(template, topic):
        for i in template.topic_match_idx:
            if template.topic[i] != topic[i]:
                return False
        return True

    def format(self, topic, value):
        topic_parsed = MessageTemplates.parse_topic(topic)

        result = []
        for template in self.templates:
            if self.is_matched(template, topic_parsed):
                message = template.message
                for variable_name in template.variables_dict:
                    variable_idx = template.variables_dict[variable_name]
                    variable_value = topic_parsed[variable_idx]
                    message = message.replace("{" + variable_name + "}", variable_value)

                if template.condition_dict:
                    if value in template.condition_dict:
                        formatted_value = template.condition_dict[value]
                    else:
                        formatted_value = value
                    message = message.replace("{value}", formatted_value)

                message = message.replace("{message}", value)
                result.append(message)


        return result

    @staticmethod
    def parse_topic(name):
        topic_split = name.split("/")
        if not topic_split[0]:
            topic_split = topic_split[1:]
        return topic_split
