import os
import json
from datetime import datetime

import yaml

from insula_earthcode_publication_tool.logger import log


def create_experiment_collection(experiment_id, experiment_title,
                                 experiment_description, experiment_license, experiment_version,
                                 experiment_keywords, experiment_formats, experiment_workflow,
                                 experiment_workflow_title, experiment_product, experiment_product_title):
    """Create an experiment collection template from the provided information."""

    # Create the collection
    collection = {
        'id': experiment_id,
        'type': 'Feature',
        "conformsTo": ["http://www.opengis.net/spec/ogcapi-records-1/1.0/req/record-core"],
        "geometry": None,
        "properties": {
            "title": experiment_title,
            "description": experiment_description,
            "type": "experiment",
            "formats": [{"name": f} for f in experiment_formats],
            "updated": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "created": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "keywords": experiment_keywords,
            "license": experiment_license,
            "version": experiment_version,
            "osc:workflow": experiment_workflow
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
                "title": "Experiments"
            },
            {
                "rel": "child",
                "href": f"../../products/{experiment_product}/collection.json",
                "type": "application/json",
                "title": f"{experiment_product_title}"
            },
            {
                "rel": "related",
                "href": f"../../workflows/{experiment_workflow}/collection.json",
                "type": "application/json",
                "title": f"Workflow: {experiment_workflow_title}"
            },
            {
                "rel": "input",
                "href": "./input.yaml",
                "type": "application/yaml",
                "title": "Input parameters"
            },
            {
                "rel": "environment",
                "href": "./environment.yaml",
                "type": "application/yaml",
                "title": "Execution environment"
            },
            {
                "rel": "self",
                "href": f"https://esa-earthcode.github.io/open-science-catalog-metadata/experiments/{experiment_id}/record.json",
                "type": "application/json"
            }
        ]
    }

    return collection


def create_experiment_stac_from_template(experiment_yaml, target):
    with open(experiment_yaml, 'r') as file:
        data = yaml.safe_load(file)

        for k, v in data.items():
            if v is None:
                log.error(f"The Project YAML contains an empty value for the following field: {k}")
                raise Exception(f"The Project YAML contains an empty value for the following field: {k}")

        experiment_id = data['id']
        experiment_title = data['title']
        experiment_description = data['description']
        experiment_license = data['license']
        experiment_workflow = data['workflow']
        experiment_workflow_title = data['workflow-title']
        experiment_product = data['product']
        experiment_product_title = data['product-title']
        experiment_version = data['version']

        experiment_keywords = data['keywords']
        experiment_formats = data['formats']

        experiment_contacts = data['contacts']
        experiment_themes = data['themes']
        experiment_links = data['links']

    # create experiment collection
    experiment_collection = create_experiment_collection(experiment_id, experiment_title, experiment_description,
                                                         experiment_license, experiment_version, experiment_keywords,
                                                         experiment_formats, experiment_workflow,
                                                         experiment_workflow_title, experiment_product,
                                                         experiment_product_title)

    # add contacts
    experiment_collection['properties']['contacts'] = []
    for contact in experiment_contacts:
        c = {
            "name": contact['name'],
            "roles": contact['roles']
        }
        if contact.get('position', None):
            c['position'] = contact['position']
        if contact.get('organization', None):
            c['organization'] = contact['organization']
        if contact.get('contact_instructions', None):
            c['contactInstructions'] = contact['contact_instructions']
        if contact.get('links', None):
            c['links'] = [
                {
                    "href": link,
                    "rel": "about",
                    "type": "text/html"
                } for link in contact.get('links', None)]

        experiment_collection['properties']['contacts'].append(c)

    # add custom theme schemas
    experiment_collection['properties']['themes'] = []
    for theme in experiment_themes:
        allowed_themes = ['atmosphere', 'cryosphere', 'land', 'magnetosphere-ionosphere', 'oceans', 'solid-earth']
        assert theme in allowed_themes

        experiment_collection['links'].append(
            {
                "rel": 'related',
                "href": f"../../themes/{theme}/catalog.json",
                "type": "application/json",
                "title": f"Theme: {theme.replace('-', ' ').title()}"
            }
        )

        experiment_collection['properties']['themes'].append(
            {
                "scheme": "https://github.com/stac-extensions/osc#theme",
                "concepts": [{"id": theme}]
            }
        )

    # add links
    for link in experiment_links:
        experiment_collection['links'].append(
            {
                "rel": link['rel'],
                "href": link['href'],
                "type": "application/json",
                "title": link['title']
            }
        )

    # save this file and copy it to the catalog/experiments/{experiment-id}/record.json
    with open(os.path.join(target, 'experiment_record.json'), 'w') as f:
        json.dump(experiment_collection, f, indent=2)
