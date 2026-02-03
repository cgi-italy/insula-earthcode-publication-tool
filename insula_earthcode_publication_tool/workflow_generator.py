import os
import json
from datetime import datetime

import yaml

from insula_earthcode_publication_tool.logger import log


def create_workflow_collection(workflow_id, workflow_title,
                               workflow_description, workflow_license, workflow_version,
                               workflow_keywords, workflow_formats, workflow_project, workflow_project_title):
    """Create a workflow collection template from the provided information."""

    # Create the collection

    collection = {
        'id': workflow_id,
        'type': 'Feature',
        'geometry': None,
        "conformsTo": ["http://www.opengis.net/spec/ogcapi-records-1/1.0/req/record-core"],
        "properties": {
            "title": workflow_title,
            "description": workflow_description,
            "osc:type": "workflow",
            "osc:project": workflow_project,
            "osc:status": "completed",
            "formats": [{"name": f} for f in workflow_formats],
            "updated": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "created": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "keywords": workflow_keywords,
            "license": workflow_license,
            "version": workflow_version
        },
        "linkTemplates": [],
        "links": [

            {
                "rel": "root",
                "href": "../../catalog.json",
                "type": "application/json",
                "title": "Open Science Catalog"
            },
            {
                "rel": "parent",
                "href": "../catalog.json",
                "type": "application/json",
                "title": "Workflows"
            },
            {
                "rel": "related",
                "href": f"../../projects/{workflow_project}/collection.json",
                "type": "application/json",
                "title": f"Project: {workflow_project_title}"
            },
            {
                "rel": "self",
                "href": f"https://esa-earthcode.github.io/open-science-catalog-metadata/workflows/{workflow_id}/record.json",
                "type": "application/json"
            }
        ]

    }

    return collection


def create_workflow_stac_from_template(project_yaml, target):
    with open(project_yaml, 'r') as file:
        data = yaml.safe_load(file)

        for k, v in data.items():
            if v is None:
                log.error(f"The Project YAML contains an empty value for the following field: {k}")
                raise Exception(f"The Project YAML contains an empty value for the following field: {k}")

        workflow_id = data['id']
        workflow_title = data['title']
        workflow_description = data['description']
        workflow_license = data['license']
        workflow_project = data['project']
        workflow_project_title = data['project-title']
        workflow_version = data['version']

        workflow_keywords = data['keywords']
        workflow_formats = data['formats']

        workflow_contacts = data['contacts']
        workflow_themes = data['themes']
        workflow_links = data['links']

    # create workflow collection
    workflow_collection = create_workflow_collection(workflow_id, workflow_title, workflow_description,
                                                     workflow_license, workflow_version, workflow_keywords,
                                                     workflow_formats, workflow_project, workflow_project_title)

    # add contacts
    workflow_collection['properties']['contacts'] = []
    for contact in workflow_contacts:
        c = {
            "name": contact['name'],
            "roles": contact['roles']
        }
        if contact.get('emails', None):
            c['emails'] = [{"value": email} for email in contact.get('emails', None)]

        workflow_collection['properties']['contacts'].append(c)

    # add custom theme schemas
    workflow_collection['properties']['themes'] = []
    for theme in workflow_themes:
        allowed_themes = ['atmosphere', 'cryosphere', 'land', 'magnetosphere-ionosphere', 'oceans', 'solid-earth']
        assert theme in allowed_themes

        workflow_collection['links'].append(
            {
                "rel": 'related',
                "href": f"../../themes/{theme}/catalog.json",
                "type": "application/json",
                "title": f"Theme: {theme.replace('-', ' ').title()}"
            }
        )

        workflow_collection['properties']['themes'].append(
            {
                "scheme": "https://github.com/stac-extensions/osc#theme",
                "concepts": [{"id": theme}]
            }
        )

    # add links
    for link in workflow_links:
        workflow_collection['links'].append(
            {
                "rel": link['rel'],
                "href": link['href'],
                "type": "application/json",
                "title": link['title']
            }
        )

    # save this file and copy it to the catalog/workflows/{workflow-id}/record.json
    with open(os.path.join(target, 'workflow_record.json'), 'w') as f:
        json.dump(workflow_collection, f, indent=2)
