"""Offline characterization of real scraper functions; no live requests."""
from pathlib import Path
import contextlib
import io
import socket
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import rockauto_scraper as scraper

HTML = (Path(__file__).parent / 'fixtures/listings.html').read_text(encoding='utf-8')

class ScraperTests(unittest.TestCase):
    def setUp(self):
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.object(socket.socket, 'connect', side_effect=AssertionError('Offline test')))
        self.stack.enter_context(patch.object(socket.socket, 'connect_ex', side_effect=AssertionError('Offline test')))
        self.stack.enter_context(patch.object(socket, 'create_connection', side_effect=AssertionError('Offline test')))
        self.response = Mock(text=HTML)
        self.get = self.stack.enter_context(patch.object(scraper.requests, 'get', return_value=self.response))
        self.stack.enter_context(patch.object(scraper.time, 'sleep'))
        self.stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.temp = Path(self.stack.enter_context(tempfile.TemporaryDirectory()))
        for key, filename in [('INPUT_CSV','parts.csv'),('OUTPUT_CSV','run.csv'),('HISTORY_CSV','history.csv')]:
            self.stack.enter_context(patch.object(scraper, key, str(self.temp / filename)))

    def test_search_encodes_input(self):
        self.assertEqual(scraper.build_search_url('A &/001'), 'https://www.rockauto.com/en/partsearch/?partnum=A+%26%2F001')

    def test_extracts_own_listing_total_and_details(self):
        rows = scraper.scrape_one_page('https://example.invalid')
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['price_value'], 24.5)
        self.assertEqual(rows[0]['details'], 'Example specification')
        self.assertEqual(rows[0]['category'], 'Example component')
        self.assertEqual(rows[0]['manufacturer_number'], 'DEMO-100')
        self.response.raise_for_status.assert_called_once()

    def test_missing_price_keeps_listing(self):
        row = scraper.scrape_one_page('https://example.invalid')[1]
        self.assertIsNone(row['price_value'])
        self.assertEqual(row['manufacturer_number'], 'DEMO-100-ALT')
        self.assertNotIn('availability', row)

    def test_output_schema_and_query_tag(self):
        result = scraper.scrape_for_part('DEMO-100')
        self.assertEqual(result.columns.tolist(), scraper.desired_order)
        self.assertEqual(result.searched_partnum.tolist(), ['DEMO-100', 'DEMO-100'])
        self.assertTrue(result.source_url.str.endswith('?partnum=DEMO-100').all())

    def test_price_format_limitations_are_visible(self):
        cases = [('$1,234.56',1234.56), ('EUR12,34',1234), ('-$5.00',5), ('Call for price',None)]
        for source, expected in cases:
            with self.subTest(source=source):
                self.assertEqual(scraper.parse_price(source), expected)

    def test_next_product_can_leak_into_details(self):
        soup = scraper.BeautifulSoup('<table><tr id="first"><td>First product</td></tr><tr><td><span class="listing-footnote-text">Category: Wrong product</span><span class="span-link-underline-remover">Wrong detail</span></td></tr></table>', 'lxml')
        row = soup.find('tr', id='first')
        self.assertEqual(scraper.find_category_for_row(row), 'Wrong product')
        self.assertEqual(scraper.find_details_for_row(row), 'Wrong detail')

    def test_repeated_inputs_and_history_are_retained(self):
        Path(scraper.INPUT_CSV).write_text('partnum\nDEMO-100\nDEMO-100\n', encoding='utf-8')
        scraper.main()
        self.assertEqual(len(scraper.pd.read_csv(scraper.OUTPUT_CSV)),4)
        self.assertEqual(Path(scraper.OUTPUT_CSV).read_bytes(), Path(scraper.HISTORY_CSV).read_bytes())
        scraper.main()
        self.assertEqual(len(scraper.pd.read_csv(scraper.OUTPUT_CSV)),4)
        self.assertEqual(len(scraper.pd.read_csv(scraper.HISTORY_CSV)),8)

    def test_input_failure_already_removed_previous_output(self):
        Path(scraper.OUTPUT_CSV).write_text('previous session', encoding='utf-8')
        Path(scraper.INPUT_CSV).write_text('wrong_header\nDEMO-100\n', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'partnum'):
            scraper.main()
        self.assertFalse(Path(scraper.OUTPUT_CSV).exists())

    def test_empty_search_has_no_status_row(self):
        self.response.text = '<html><body>No products</body></html>'
        Path(scraper.INPUT_CSV).write_text('partnum\nDEMO-100\n', encoding='utf-8')
        scraper.main()
        self.assertFalse(Path(scraper.OUTPUT_CSV).exists())
        self.assertFalse(Path(scraper.HISTORY_CSV).exists())

    def test_http_error_has_no_status_row(self):
        self.response.raise_for_status.side_effect = scraper.requests.HTTPError('Fictional failure')
        Path(scraper.INPUT_CSV).write_text('partnum\nDEMO-100\n', encoding='utf-8')
        scraper.main()
        self.assertFalse(Path(scraper.OUTPUT_CSV).exists())

    def test_pandas_na_identifier_is_skipped(self):
        Path(scraper.INPUT_CSV).write_text('partnum\nNA\nDEMO-100\n', encoding='utf-8')
        scraper.main()
        self.assertEqual(self.get.call_count,1)

    def test_separate_writes_can_diverge(self):
        Path(scraper.INPUT_CSV).write_text('partnum\nDEMO-100\n', encoding='utf-8')
        original = scraper.pd.DataFrame.to_csv
        def fail_history(df, path, *args, **kwargs):
            if str(path) == scraper.HISTORY_CSV:
                raise OSError('Fictional history write failure')
            return original(df, path, *args, **kwargs)
        with patch.object(scraper.pd.DataFrame, 'to_csv', fail_history):
            scraper.main()
        self.assertTrue(Path(scraper.OUTPUT_CSV).exists())
        self.assertFalse(Path(scraper.HISTORY_CSV).exists())

if __name__ == '__main__':
    unittest.main()
