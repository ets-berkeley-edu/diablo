"""
Copyright ©2025. The Regents of the University of California (Regents). All Rights Reserved.

Permission to use, copy, modify, and distribute this software and its documentation
for educational, research, and not-for-profit purposes, without fee and without a
signed licensing agreement, is hereby granted, provided that the above copyright
notice, this paragraph and the following two paragraphs appear in all copies,
modifications, and distributions.

Contact The Office of Technology Licensing, UC Berkeley, 2150 Shattuck Avenue,
Suite 510, Berkeley, CA 94720-1620, (510) 643-7201, otl@berkeley.edu,
http://ipira.berkeley.edu/industry-info for commercial licensing opportunities.

IN NO EVENT SHALL REGENTS BE LIABLE TO ANY PARTY FOR DIRECT, INDIRECT, SPECIAL,
INCIDENTAL, OR CONSEQUENTIAL DAMAGES, INCLUDING LOST PROFITS, ARISING OUT OF
THE USE OF THIS SOFTWARE AND ITS DOCUMENTATION, EVEN IF REGENTS HAS BEEN ADVISED
OF THE POSSIBILITY OF SUCH DAMAGE.

REGENTS SPECIFICALLY DISCLAIMS ANY WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. THE
SOFTWARE AND ACCOMPANYING DOCUMENTATION, IF ANY, PROVIDED HEREUNDER IS PROVIDED
"AS IS". REGENTS HAS NO OBLIGATION TO PROVIDE MAINTENANCE, SUPPORT, UPDATES,
ENHANCEMENTS, OR MODIFICATIONS.
"""

from datetime import datetime, timedelta
from unittest.mock import MagicMock

from KalturaClient.Plugins.Schedule import KalturaScheduleEvent

from diablo.externals.kaltura import Kaltura
from diablo.lib.util import default_timezone


class TestSetEventMeetingAttributes:

    @staticmethod
    def _next_tuesday_after_a_week():
        day = datetime.now(default_timezone()).date() + timedelta(days=7)
        while day.weekday() != 1:
            day += timedelta(days=1)
        return day

    def test_until_is_not_before_end_of_final_event(self, app):
        """With one occurrence left in the term, 'until' must not precede that event's end (regression: pytz LMT offset)."""
        last_day = self._next_tuesday_after_a_week().strftime('%Y-%m-%d')
        app.config['CURRENT_TERM_RECORDINGS_BEGIN'] = last_day
        app.config['CURRENT_TERM_RECORDINGS_END'] = last_day
        meeting = {
            'days': 'TU',
            'startTime': '17:00',
            'endTime': '18:00',
            'startDate': f'{last_day} 00:00:00',
            'endDate': f'{last_day} 00:00:00',
        }
        event = KalturaScheduleEvent(summary='TEST 101 LEC 001')

        Kaltura._set_event_meeting_attributes(MagicMock(), event, meeting, None)

        until = event.recurrence.until
        assert until >= event.endDate
        # 'until' falls on the last meeting day, in Pacific time, and adds no extra occurrence.
        until_local = datetime.fromtimestamp(until, tz=default_timezone())
        assert until_local.strftime('%Y-%m-%d') == last_day
        assert until_local.utcoffset() == datetime.fromtimestamp(event.endDate, tz=default_timezone()).utcoffset()
