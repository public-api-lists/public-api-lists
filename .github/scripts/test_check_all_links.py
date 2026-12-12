"""Offline tests for the scheduled link checker."""

import unittest
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from check_all_links import check_url


class Response(BytesIO):
    def getcode(self):
        return 200


class CheckUrlTests(unittest.TestCase):
    def test_request_sequence(self):
        cases = [
            ([200], 200),
            ([403], 403),
            ([404], 404),
            ([429], 429),
            ([405, 200], 200),
            ([405, 404], 404),
            ([405, 405], 405),
            ([405, None], 0),
            ([None, 200], 200),
            ([None, None], 0),
        ]
        url = "https://example.org/docs"
        for statuses, expected in cases:
            with self.subTest(statuses=statuses):
                replies = []
                for status in statuses:
                    if status is None:
                        replies.append(URLError("offline"))
                    elif status == 200:
                        replies.append(Response())
                    else:
                        replies.append(HTTPError(url, status, "error", {}, BytesIO()))
                with patch("check_all_links.urlopen", side_effect=replies) as request:
                    result = check_url({"url": url})
                self.assertEqual(result, {"url": url, "status": expected})
                calls = [call.args[0] for call in request.call_args_list]
                self.assertEqual([r.get_method() for r in calls], ["HEAD", "GET"][:len(statuses)])
                self.assertTrue(all(r.full_url == url for r in calls))


if __name__ == "__main__":
    unittest.main()
