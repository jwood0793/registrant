# -*- coding: UTF-8 -*-
"""Preparing the tests to be executed."""
import sys
import os
import struct
import tempfile
import importlib.util
import zipfile

# adding the project folder to support running test files individually and
# from the IDE
sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..')))
import registrant  # noqa: E402,F401

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')

temp_dir = tempfile.gettempdir()
for gdb_zip in ('Adv_ogr_gdb.zip', 'Basic_ogr_gdb.zip'):
    with zipfile.ZipFile(os.path.join(DATA_DIR, gdb_zip), 'r') as zip_ref:
        zip_ref.extractall(temp_dir)

NO_OGR_ENV_MESSAGE = """
Running tests with Python installation with no ogr available"""
NO_ARCPY_ENV_MESSAGE = """
Running tests with Python installation with no arcpy available"""

TEST_CONFIG = {
    'Basic': {
        'name': 'Basic',
        'json_results': os.path.join(DATA_DIR, 'Basic.json'),
        'xml_schema': os.path.join(DATA_DIR, 'XmlBasicSchema.xml'),
    },
    'Advanced': {
        'name': 'Adv',
        'json_results': os.path.join(DATA_DIR, 'Adv.json'),
        'xml_schema': os.path.join(DATA_DIR, 'XmlAdvSchema.xml'),
    },
    'Basic_ogr': {
        'name': 'Basic_ogr',
        'json_results': os.path.join(DATA_DIR, 'Basic_ogr.json'),
        'ogr_geodatabase': os.path.join(temp_dir, 'Basic_ogr.gdb'),
    },
    'Advanced_ogr': {
        'name': 'Adv_ogr',
        'json_results': os.path.join(DATA_DIR, 'Adv_ogr.json'),
        'ogr_geodatabase': os.path.join(temp_dir, 'Adv_ogr.gdb'),
    },
    'Complete': {
        'name': 'Complete',
        'json_results': os.path.join(DATA_DIR, 'Compl.json'),
        'xml_schema': os.path.join(DATA_DIR, 'XmlComplSchema.xml'),
    },
}

PYTHON_VERSION = '_{version}_{struct_size}bit'.format(
    version=sys.version.split(' ')[0],
    struct_size=str(struct.calcsize('P') * 8),
)


# ----------------------------------------------------------------------
def prepare_test(test_type):
    """Prepare the geodatabase data for running tests on."""
    cfg = TEST_CONFIG[test_type]
    test_type = cfg['name']
    out_report_folder = os.path.join(tempfile.gettempdir(), test_type)
    if not os.path.exists(out_report_folder):
        os.mkdir(out_report_folder)

    if importlib.util.find_spec('arcpy') is not None:
        import arcpy
        arcpy.env.overwriteOutput = True
        xml_schema = cfg['xml_schema']
        in_gdb = arcpy.management.CreateFileGDB(
            out_folder_path=out_report_folder,
            out_name=test_type,
        ).getOutput(0)
        arcpy.management.ImportXMLWorkspaceDocument(
            target_geodatabase=in_gdb,
            in_file=xml_schema,
            import_type='SCHEMA_ONLY',
        )
    else:
        in_gdb = cfg['ogr_geodatabase']

    json_results = cfg['json_results']
    return (in_gdb, out_report_folder, json_results)
