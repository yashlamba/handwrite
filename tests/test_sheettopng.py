import os
import shutil
import tempfile
import unittest

import cv2
import numpy as np

from handwrite.sheettopng import SHEETtoPNG, ALL_CHARS


class TestSHEETtoPNG(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.mkdtemp()
        self.sheets_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "test_data" + os.sep + "sheettopng",
        )
        self.converter = SHEETtoPNG()

    def tearDown(self):
        shutil.rmtree(self.directory)

    def test_convert(self):
        # Single sheet input
        excellent_scan = os.path.join(self.sheets_path, "excellent.jpg")
        config = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "test_data",
            "config_data",
            "default.json",
        )
        self.converter.convert(excellent_scan, self.directory, config)
        for i in ALL_CHARS:
            self.assertTrue(
                os.path.exists(os.path.join(self.directory, f"{i}", f"{i}.png"))
            )

    def test_missing_sheet(self):
        with self.assertRaises(FileNotFoundError):
            self.converter.detect_characters(
                os.path.join(self.directory, "missing.jpg"), 200
            )

    def test_unreadable_sheet(self):
        not_an_image = os.path.join(self.directory, "sheet.jpg")
        with open(not_an_image, "w") as f:
            f.write("not an image")
        with self.assertRaisesRegex(ValueError, "Could not read the sheet image"):
            self.converter.detect_characters(not_an_image, 200)

    def test_blank_sheet(self):
        blank = os.path.join(self.directory, "blank.png")
        cv2.imwrite(blank, np.full((800, 600, 3), 255, dtype=np.uint8))
        with self.assertRaisesRegex(ValueError, "Detected 0 character boxes"):
            self.converter.detect_characters(blank, 200)

    def test_partial_sheet(self):
        # Keep only the top half of a good scan: some rows of boxes are missing
        image = cv2.imread(os.path.join(self.sheets_path, "excellent.jpg"))
        partial = os.path.join(self.directory, "partial.png")
        cv2.imwrite(partial, image[: image.shape[0] // 2])
        with self.assertRaisesRegex(ValueError, "expected 80"):
            self.converter.detect_characters(partial, 200)

    # TODO Once all the errors are done for detect_characters
    # Write tests to check each kind of scan and whether it raises
    # helpful errors, Boilerplate below:
    # def test_detect_characters(self):
    #     scans = ["excellent", "good", "average"]
    #     for scan in scans:
    #         detected_chars = self.converter.detect_characters(
    #             os.path.join(self.sheets_path, f"{scan}.jpg")
    #         )
