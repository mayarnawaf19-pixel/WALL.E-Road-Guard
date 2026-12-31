import unittest
from unittest.mock import Mock
from bridge import Board, parse, encode


class BridgeTests(unittest.TestCase):
    def test_exchange(self):
        board = Board.__new__(Board)
        board.link = Mock()
        board.link.write.side_effect = len
        board.link.readline.return_value = b"ACTION 1 LEFT Q 1 3 2 0 US 100\r\n"
        self.assertEqual(board.predict([0]*20), (1,[1,3,2,0],100))
        board.link.readline.return_value = b""
        with self.assertRaises(ValueError):
            board.predict([0]*20)
        board.link.close.assert_called_once()

    def test_bad_packets(self):
        for x in ([0]*19, [2]*20, [float("nan")]*20):
            with self.assertRaises(ValueError):
                encode(x)
        for msg in (b"ERR FRAME\n",b"ACTION 1 RIGHT Q 1 2 0 0 US 1\n",
                    b"ACTION 2 RIGHT Q 1 3 0 0 US 1\n"):
            with self.assertRaises(ValueError):
                parse(msg)
