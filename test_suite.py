import unittest
import os
import shutil
import json
import sqlite3
from pathlib import Path
from organizer import organize_files
from duplicate_detector import find_duplicates
from undo_manager import undo_last_operation
from config_manager import load_settings, save_settings
from db_manager import get_audit_history, log_audit

class TestSmartFileOrganizer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Set up a dedicated test directory."""
        cls.test_dir = Path("deploy_test_env")
        if cls.test_dir.exists():
            shutil.rmtree(cls.test_dir)
        cls.test_dir.mkdir()

    def setUp(self):
        """Prepare files for each test."""
        # Create dummy files
        (self.test_dir / "image1.jpg").write_text("image content 1")
        (self.test_dir / "image2.jpg").write_text("image content 1") # Duplicate of 1
        (self.test_dir / "doc1.pdf").write_text("pdf content")
        (self.test_dir / "script.py").write_text("print('hello')")
        (self.test_dir / "random.xyz").write_text("unknown type")
        
        # Ensure logs and reports dirs exist
        Path("logs").mkdir(exist_ok=True)
        Path("reports").mkdir(exist_ok=True)

    def tearDown(self):
        """Clean up organized folders but keep root for next test if needed, 
        or just wipe everything and let setUp recreate it."""
        for item in self.test_dir.iterdir():
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()

    @classmethod
    def tearDownClass(cls):
        """Final cleanup."""
        if cls.test_dir.exists():
            shutil.rmtree(cls.test_dir)

    def test_01_organization_logic(self):
        """Endpoint: File Organization"""
        result = organize_files(str(self.test_dir))
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["moved"], 5)
        
        # Verify folder structure
        self.assertTrue((self.test_dir / "Images" / "image1.jpg").exists())
        self.assertTrue((self.test_dir / "Documents" / "doc1.pdf").exists())
        self.assertTrue((self.test_dir / "Code Files" / "script.py").exists())
        self.assertTrue((self.test_dir / "Others" / "random.xyz").exists())

    def test_02_duplicate_detection(self):
        """Endpoint: Duplicate Detection"""
        # First organize to put files in subfolders
        organize_files(str(self.test_dir))
        
        # Detect duplicates recursively
        result = find_duplicates(str(self.test_dir), recursive=True)
        self.assertEqual(result["status"], "success")
        self.assertEqual(len(result["duplicates"]), 1)
        
        # Check if the duplicate pair is correct
        dup_set = result["duplicates"][0]
        self.assertTrue(any("image1.jpg" in p for p in dup_set))
        self.assertTrue(any("image2.jpg" in p for p in dup_set))

    def test_03_undo_functionality(self):
        """Endpoint: Undo Manager"""
        # 1. Organize
        organize_files(str(self.test_dir))
        self.assertFalse((self.test_dir / "image1.jpg").exists())
        
        # 2. Undo
        result = undo_last_operation()
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["undone_count"], 5)
        
        # 3. Verify files are back in root
        self.assertTrue((self.test_dir / "image1.jpg").exists())
        self.assertTrue((self.test_dir / "doc1.pdf").exists())
        self.assertFalse((self.test_dir / "Images").exists()) # Folders might remain but should be empty/logic handles it

    def test_04_audit_database(self):
        """Endpoint: SQLite Audit System"""
        initial_logs = get_audit_history()
        
        log_audit("TEST_OP", "Testing deployment reliability")
        
        updated_logs = get_audit_history()
        self.assertEqual(len(updated_logs), len(initial_logs) + 1)
        self.assertEqual(updated_logs[0][3], "TEST_OP")

    def test_05_config_management(self):
        """Endpoint: Settings Integrity"""
        settings = load_settings()
        self.assertIn("EXTENSION_MAPPING", settings)
        
        # Modify and save
        original_mapping = settings["EXTENSION_MAPPING"].copy()
        settings["EXTENSION_MAPPING"]["TestCategory"] = ["test"]
        save_settings(settings)
        
        # Reload and verify
        reloaded = load_settings()
        self.assertIn("TestCategory", reloaded["EXTENSION_MAPPING"])
        
        # Restore original for other tests
        reloaded["EXTENSION_MAPPING"] = original_mapping
        save_settings(reloaded)

if __name__ == "__main__":
    unittest.main()
