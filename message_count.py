from functools import cached_property
from test.test_descrtut import defaultdict

#!/usr/bin/env python
"""\
This small project counts the amount of matches of a given string (in this case, the poo emoji)
per person in a month.

It takes in a text file containing the chat logs from WhatsApp, which has a default format of
    [{DAY}/{MONTH}/{YEAR} {HOURS}:{MINUTES}:{SECONDS}] {USERNAME}: {MESSAGE}

Then parses the lines from the file to count the matches and saves them in a defaultdict to
increment the count, arranged per month, per person.

It outputs the sorted result of counts per month, in order from greatest to lowest.

Usage: python message_count.py [string_to_match file_path]

By default, string_to_match is the poo emoji; and file_path is a file called _chat.txt
since that's the default name of WhatsApp's chat log.
"""

import os
import re
import sys
from datetime import datetime, timedelta

# regex to find a person's username
PERSON_MATCH = r"\] .*: "

# default file path (this folder + _chat.txt)
FILE_PATH = os.path.dirname(os.path.realpath(__file__)) + "/_chat.txt"

# default string to match
STRING_TO_MATCH = "💩"


class Message:
    date: datetime
    date_from_prev: timedelta
    person: str
    msg: str

    def __init__(
        self,
        date: datetime,
        date_from_prev: timedelta,
        person: str,
        msg: str,
    ):
        self.date = date
        self.date_from_prev = date_from_prev
        self.person = person
        self.msg = msg

    def __repr__(self) -> str:
        return f"Message(date={self.date}, date_from_prev={self.date_from_prev}, person={self.person}, msg={self.msg})"


class MessageList:
    messages: list[Message]

    def __init__(self, messages: list[Message]):
        self.messages = messages

    @cached_property
    def persons(self) -> set[str]:
        return set(map(lambda x: x.person, self.messages))

    def message_count_by_person(self, person) -> int:
        return len(list(filter(lambda x: x.person == person, self.messages)))

    def filter_by_person(self, person: str) -> list[Message]:
        return list(filter(lambda x: x.person == person, self.messages))


def parse_messages(file_path: str) -> MessageList:
    """Parses the messages from a WhatsApp chat log file

    :param file_path: The file location of the chat log
    :type file_path: str
    :returns: a list of messages parsed from the file, into the Message class
    :rtype: MessageList
    """

    list_messages = []
    diff_time = timedelta(hours=0)
    most_recent_date = None

    with open(file_path, "r") as f:
        for line in f:
            line = line.strip("‎")
            regexp = re.compile(r"\[\d\d\/\d\d\/\d\d, \d\d:\d\d:\d\d\] \w+ \w+:")
            m = regexp.search(line)
            if m:
                date_and_person = m.group(0)
                date = datetime.strptime(date_and_person[1:18], "%d/%m/%y, %H:%M:%S")
                person = date_and_person[21:-1]
                if most_recent_date is None:
                    most_recent_date = date

                diff_time = date - most_recent_date

                list_messages.append(
                    Message(
                        date,
                        diff_time,
                        person,
                        regexp.sub("", line.strip()).strip().strip("‎"),
                    )
                )

                most_recent_date = date

    return MessageList(list_messages)


def parse_input(args: list[str]) -> tuple[str, str]:
    """Parses the input passed as command line arguments."""

    # if no additional arguments, use default values
    if len(sys.argv) == 1:
        return STRING_TO_MATCH, FILE_PATH

    # if only one argument, use it as string_to_match and return default file_path
    elif len(sys.argv) == 2:
        return args[1], FILE_PATH

    # if two arguments, use them as string_to_match and file_path
    elif len(sys.argv) == 3:
        return args[1], args[2]

    else:
        raise Exception(
            "Wrong number of arguments; expecting only 2: string_to_match and file_path"
        )


if __name__ == "__main__":

    # Parse the command line arguments
    string_to_match, file_path = parse_input(sys.argv)

    # Parse messages
    msgs = parse_messages(file_path)

    # Message count by person
    user_count = defaultdict(int)
    for person in msgs.persons:
        user_count[person] = msgs.message_count_by_person(person)
    user_count_sorted = dict(
        sorted(user_count.items(), key=lambda x: x[1], reverse=True)
    )
    print("Message count ranking:")
    for person in user_count_sorted:
        print(f"\t{person}: {user_count[person]}")

    print("\nAverage time between messages per person:")
    for person in msgs.persons:
        msgs_person = msgs.filter_by_person(person)
        total_time_person = sum((m.date_from_prev for m in msgs_person), timedelta())
        average_time_person = total_time_person / len(msgs_person)
        print(f"\t{person}: {average_time_person}")

    print("\nAverage reply time:")
    current_person = ""
    prev_msg_date = datetime.strptime("03/08/25, 13:00:01", "%d/%m/%y, %H:%M:%S")
    reply_times = []
    for m in msgs.messages:
        if m.person != current_person:
            current_person = m.person
            reply_times.append(m.date - prev_msg_date)

        prev_msg_date = m.date

    average_reply_time = sum(reply_times, timedelta()) / len(reply_times)
    print(f"\t{average_reply_time}")

    # Top 5 longest times without messages
    msgs_sorted_by_time_diff = sorted(reply_times, reverse=True)
    print("\nTop 5 tempo sem encher o saco um do outro:")
    for m in msgs_sorted_by_time_diff[:5]:
        print(f"\t{m}")
