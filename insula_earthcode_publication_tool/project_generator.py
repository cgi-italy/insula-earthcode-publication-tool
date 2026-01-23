import os
from datetime import datetime

import pystac
import yaml

from insula_earthcode_publication_tool.logger import log


def _add_themes(collection, themes_to_add):
    """Add themes to the collection custom fields and add links to the themes collection."""
    allowed_themes = ['atmosphere', 'cryosphere', 'land', 'magnetosphere-ionosphere', 'oceans', 'solid-earth']

    themes_list = []
    for theme in themes_to_add:
        assert theme in allowed_themes

        # add the correct link
        collection.add_link(
            pystac.Link(rel="related",
                        target=f"../../themes/{theme}/catalog.json",
                        media_type="application/json",
                        title=f"Theme: {theme.replace('-', ' ').title()}")
        )

        themes_list.append(
            {
                "scheme": "https://github.com/stac-extensions/osc#theme",
                "concepts": [{"id": theme}]
            }
        )

    # Add themes to the custom fields
    collection.extra_fields.update(
        {
            "themes": themes_list
        }
    )


def _add_links(collection, links):
    """Add links from the collection to outside websites."""
    pystac_links = []

    for link in links:
        pystac_links.append(pystac.Link(rel=link['rel'], target=link['href'], title=link['title'])),

    collection.add_links(pystac_links)


def _add_contacts(collection, project_contacts):
    """Create a contact template"""
    contacts = []
    for contact in project_contacts:
        c = {
            "name": contact['name'],
            "roles": contact['roles']
        }
        if contact.get('emails', None):
            c['emails'] = [{"value": email} for email in contact.get('emails', None)]

        contacts.append(c)

    collection.extra_fields.update({
        "contacts": contacts
    })


def _create_project_collection(project_id, project_title, project_description,
                               project_status, extent, project_license):
    """Create project collection template from the provided information."""

    # Create the collection
    collection = pystac.Collection(
        id=project_id,
        description=project_description,
        extent=extent,
        license=project_license,
        title=project_title,
        extra_fields={
            "osc:status": project_status,
            "osc:type": "project",
            "updated": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
        },
        stac_extensions=[
            "https://stac-extensions.github.io/osc/v1.0.0/schema.json",
            "https://stac-extensions.github.io/themes/v1.0.0/schema.json",
            "https://stac-extensions.github.io/contacts/v0.1.1/schema.json"
        ]
    )

    # Add pre-determined links
    collection.add_links([
        pystac.Link(rel="root", target="../../catalog.json", media_type="application/json",
                    title="Open Science Catalog"),
        pystac.Link(rel="parent", target="../catalog.json", media_type="application/json", title="Projects"),
        # pystac.Link(rel="self", target=f"https://esa-earthcode.github.io/open-science-catalog-metadata/projects/{
        # project_id}/collection.json", media_type="application/json"),
    ])

    return collection


def analyze_template_and_create_project_stac(project_yaml, target):
    with open(project_yaml, 'r') as file:
        data = yaml.safe_load(file)

        for k, v in data.items():
            if v is None:
                log.error(f"The Project YAML contains an empty value for the following field: {k}")
                raise Exception(f"The Project YAML contains an empty value for the following field: {k}")

        # read id, title, description, license, project status
        project_id = data['id']             # TODO Possible check if project id is already taken
        project_title = data['title']
        project_description = data['description']
        project_license = data['license']
        project_status = data['status']
        if project_status not in ["completed", "ongoing", "scheduled"]:
            log.error("The project status is invalid. Please select from: completed, ongoing, scheduled")
            raise Exception("The project status is invalid.")

        # read spatial and temporal extent
        spatial_extent = pystac.SpatialExtent(data['extent']['spatial']['bbox'])
        temporal_extent = pystac.TemporalExtent(
            [[datetime.strptime(date, "%Y-%m-%dT%H:%M:%SZ") for date in interval]
             for interval in data['extent']['temporal']['interval']]
        )
        extent = pystac.Extent(spatial=spatial_extent, temporal=temporal_extent)

        # read links, themes and contacts
        links = data['links']
        project_themes = data['themes']
        project_contacts = data['contacts']

    collection = _create_project_collection(project_id, project_title, project_description,
                                            project_status, extent, project_license)

    _add_links(collection, links)

    _add_themes(collection, project_themes)

    _add_contacts(collection, project_contacts)

    collection.validate()

    print(collection)

    # save this file and copy it to the catalog/projects/{project}/collection.json
    collection.save_object(dest_href=os.path.join(target, 'project_collection.json'))
