# -*- coding: UTF-8 -*-
"""ArcGIS Pro Python toolbox for creating geodatabase HTML reports.

Add this toolbox to an ArcGIS Pro project (Catalog pane > Toolboxes >
Add Toolbox) and run the "Create Geodatabase Report" tool. The `registrant`
package folder must sit next to this file, which it does in a clone of the
repository, so nothing needs to be installed into the Pro Python environment.
"""
import os
import sys

import arcpy

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

REPORT_OPTIONS = [
    ('versions', 'Versions'),
    ('replicas', 'Replicas'),
    ('domains', 'Domains'),
    ('domains_coded_values', 'Domain coded values'),
    ('relclasses', 'Relationship classes'),
    ('tables', 'Tables'),
    ('tables_fields', 'Table fields'),
    ('tables_subtypes', 'Table subtypes'),
    ('tables_indexes', 'Table indexes'),
    ('fcs', 'Feature classes'),
    ('fcs_fields', 'Feature class fields'),
    ('fcs_subtypes', 'Feature class subtypes'),
    ('fcs_indexes', 'Feature class indexes'),
]


class Toolbox:
    """Registrant toolbox."""

    def __init__(self):
        self.label = 'Registrant'
        self.alias = 'registrant'
        self.tools = [CreateGeodatabaseReport]


class CreateGeodatabaseReport:
    """Create an HTML report describing the contents of a geodatabase."""

    def __init__(self):
        self.label = 'Create Geodatabase Report'
        self.description = (
            'Creates an HTML report listing the domains, tables, feature '
            'classes, relationship classes, versions and replicas of a '
            'file, mobile or enterprise geodatabase.')
        self.canRunInBackground = False

    def getParameterInfo(self):
        in_gdb = arcpy.Parameter(
            displayName='Input Geodatabase',
            name='in_geodatabase',
            datatype='DEWorkspace',
            parameterType='Required',
            direction='Input')
        in_gdb.filter.list = ['Local Database', 'Remote Database']

        out_folder = arcpy.Parameter(
            displayName='Output Folder',
            name='out_folder',
            datatype='DEFolder',
            parameterType='Required',
            direction='Input')

        include = arcpy.Parameter(
            displayName='Include in Report',
            name='include',
            datatype='GPString',
            parameterType='Optional',
            direction='Input',
            multiValue=True)
        include.filter.type = 'ValueList'
        include.filter.list = [label for _key, label in REPORT_OPTIONS]
        include.value = [label for _key, label in REPORT_OPTIONS]

        open_report = arcpy.Parameter(
            displayName='Open report when finished',
            name='open_report',
            datatype='GPBoolean',
            parameterType='Optional',
            direction='Input')
        open_report.value = True

        out_report = arcpy.Parameter(
            displayName='Output Report',
            name='out_report',
            datatype='DEFile',
            parameterType='Derived',
            direction='Output')

        return [in_gdb, out_folder, include, open_report, out_report]

    def execute(self, parameters, messages):
        import registrant

        gdb_path = parameters[0].valueAsText
        out_folder = parameters[1].valueAsText
        chosen = set(parameters[2].values or [])
        open_report = bool(parameters[3].value)

        kwargs = {
            'do_report_' + key: label in chosen
            for key, label in REPORT_OPTIONS
        }

        arcpy.AddMessage('Reading {0}'.format(gdb_path))
        reporter = registrant.Reporter(gdb_path, out_folder)
        reporter.gdb2html(**kwargs)

        arcpy.AddMessage('Report written to {0}'.format(
            reporter.report_file_path))
        parameters[4].value = reporter.report_file_path

        if open_report and hasattr(os, 'startfile'):
            os.startfile(reporter.report_file_path)
