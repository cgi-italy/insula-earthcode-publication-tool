import os
from datetime import datetime

import pystac
import yaml

from insula_earthcode_publication_tool.logger import log
from insula_earthcode_publication_tool.project_generator import _add_themes, _add_links


def _create_product_collection(product_id, product_title, product_description, product_extent, product_license,
                               product_keywords, product_status, product_region, product_project_id,
                               product_project_title, product_parameters=None, product_doi=None):
    collection = pystac.Collection(
        id=product_id,
        title=product_title,
        description=product_description,
        extent=product_extent,
        license=product_license,
        keywords=product_keywords,
        stac_extensions=[
            "https://stac-extensions.github.io/osc/v1.0.0/schema.json",
            "https://stac-extensions.github.io/themes/v1.0.0/schema.json",
            "https://stac-extensions.github.io/cf/v0.2.0/schema.json"
        ]
    )

    # Add pre-determined links
    collection.remove_links(rel="root")

    collection.add_links([
        pystac.Link(rel="root", target="../../catalog.json", media_type="application/json",
                    title="Open Science Catalog"),
        pystac.Link(rel="parent", target="../catalog.json", media_type="application/json", title="Products"),
        pystac.Link(rel="self", target=f"https://esa-earthcode.github.io/open-science-catalog-metadata/products/{product_id}/collection.json", media_type="application/json"),
        pystac.Link(rel="related", target=f"../../projects/{product_project_id}/collection.json",
                    media_type="application/json", title=f"Project: {product_project_title}")
    ])

    # Add extra properties
    collection.extra_fields.update({
        "osc:project": product_project_id,
        "osc:status": product_status,
        "osc:region": product_region,
        "osc:type": "product",
        "created": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "updated": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
    })

    if product_doi is not None:
        collection.extra_fields["sci:doi"] = product_doi

    if product_parameters:
        collection.extra_fields["cf:parameter"] = [{"name": p} for p in product_parameters]

    return collection


def _add_variables(collection, variables_to_add):
    """Add variables to the collection custom fields and add links to the missions collection."""

    for variable in variables_to_add:
        # add the correct link
        collection.add_link(
            pystac.Link(rel="related",
                        target=f"../../variables/{variable}/catalog.json",
                        media_type="application/json",
                        title=f"Variable: {variable.replace('-', ' ').title()}")
        )

    # Add themes to the custom fields
    collection.extra_fields.update({"osc:variables": variables_to_add})


def _add_missions(collection, missions_to_add):
    """Add missions to the collection custom fields and add links to the missions collection."""

    for mission in missions_to_add:
        # add the correct link
        collection.add_link(
            pystac.Link(rel="related",
                        target=f"../../eo-missions/{mission}/catalog.json",
                        media_type="application/json",
                        title=f"EO Mission: {mission.replace('-', ' ').title()}"
                        )
        )

    # Add themes to the custom fields
    collection.extra_fields.update({"osc:missions": missions_to_add})


def create_product_stac_from_template(project_yaml, target):
    with (open(project_yaml, 'r') as file):
        data = yaml.safe_load(file)

        for k, v in data.items():
            if v is None:
                log.error(f"The Project YAML contains an empty value for the following field: {k}")
                raise Exception(f"The Project YAML contains an empty value for the following field: {k}")

        product_id = data['id']
        product_title = data['title']
        product_description = data['description']
        product_keywords = data['keywords']
        product_status = data['status']
        product_license = data['license']
        product_region = data['region']
        product_themes = data['themes']
        product_missions = data['missions']
        product_variables = data['variables']
        product_project_id = data['project']
        product_project_title = data['project-title']

        product_links = data['links']

        # Define spatial and temporal extent
        product_spatial_extent = pystac.SpatialExtent(data['extent']['spatial']['bbox'])
        product_temporal_extent = pystac.TemporalExtent(
            [[datetime.strptime(date, "%Y-%m-%dT%H:%M:%SZ") for date in interval]
             for interval in data['extent']['temporal']['interval']]
        )
        product_extent = pystac.Extent(spatial=product_spatial_extent, temporal=product_temporal_extent)

        # optional
        product_doi = data.get('doi', None)
        product_parameters = data.get('cf_parameters', None)

    product_collection = _create_product_collection(
        product_id, product_title, product_description, product_extent,
        product_license, product_keywords, product_status, product_region,
        product_project_id, product_project_title, product_parameters, product_doi)

    # add themes
    _add_themes(product_collection, product_themes)

    # add links
    _add_links(product_collection, product_links)

    _add_missions(product_collection, product_missions)
    _add_variables(product_collection, product_variables)

    product_collection.validate()

    # save this file and copy it to the catalog/products/{product_id}/collection.json
    product_collection.save_object(dest_href=os.path.join(target, 'product_collection.json'))
