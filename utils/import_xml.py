import uuid
from io import BytesIO
import streamlit as st
import xml.etree.ElementTree as ET


def _get_package(elem):
    package_dict = {}
    package_dict["name"] = elem.get('name')
    package_dict["ID"] = elem.get('{http://schema.omg.org/spec/XMI/2.1}idref')
    package_dict["type"] = elem.get('{http://schema.omg.org/spec/XMI/2.1}type')
    package_dict["package"] = elem.find('model').get('package')
    
    tags = []
    for tag in elem.find('tags').findall('tag'):
        tag_dict = {}
        tag_dict["name"] = tag.get('name')
        tag_dict["value"] = tag.get('value')
        #tag_dict["modelElement"] = tag.get('modelElement')
        tags.append(tag_dict)
    package_dict['tags']= tags
    
    return package_dict


def _get_class(elem):
    class_dict = {}
    class_dict["name"] = elem.get('name')
    class_dict["ID"] = elem.get('{http://schema.omg.org/spec/XMI/2.1}idref')
    class_dict["type"] = elem.get('{http://schema.omg.org/spec/XMI/2.1}type')
    class_dict["package"] = elem.find('model').get('package')
    
    tags = []
    for tag in elem.find('tags').findall('tag'):
        tag_dict = {}
        tag_dict["name"] = tag.get('name')
        tag_dict["value"] = tag.get('value')
        tags.append(tag_dict)
    class_dict['tags']= tags
    
    attributes = []
    if elem.find('attributes'):
        for attribute in elem.find("attributes").findall('attribute'):
            attribute_dict = {}
            attribute_dict['name'] = attribute.get('name')
            for property in attribute.findall('properties') :
                attribute_dict['type'] = property.get('type')
            
            for bound in attribute.findall('bounds') :
                attribute_dict['lower_bounds'] = bound.get('lower')
                attribute_dict['upper_bounds'] = bound.get('upper')
            
            tags_attribute = []
            for tag_attribute in attribute.find('tags').findall('tag'):
                tag_attribute_dict = {}
                tag_attribute_dict['name'] = tag_attribute.get('name')
                tag_attribute_dict['value'] = tag_attribute.get('value')
                tags_attribute.append(tag_attribute_dict)
            attribute_dict['tags_attribute'] = tags_attribute
            attributes.append(attribute_dict)
        class_dict['attributes'] = attributes
    
    return class_dict


def _get_datatype(elem):
    datatype_dict = {}
    datatype_dict['name'] = elem.get('name')
    datatype_dict["ID"] = elem.get('{http://schema.omg.org/spec/XMI/2.1}idref')
    datatype_dict["type"] = elem.get('{http://schema.omg.org/spec/XMI/2.1}type')
    datatype_dict["package"] = elem.find('model').get('package')
    
    tags = []
    for tag in elem.find('tags').findall('tag'):
        tag_dict = {}
        tag_dict["name"] = tag.get('name')
        tag_dict["value"] = tag.get('value')
        tags.append(tag_dict)
    datatype_dict['tags']= tags
    
    
    attributes = []
    if elem.find('attributes'):
        for attribute in elem.find("attributes").findall('attribute'):
            attribute_dict = {}
            attribute_dict['name'] = attribute.get('name')
            for property in attribute.findall('properties') :
                attribute_dict['type'] = property.get('type')
            
            for bound in attribute.findall('bounds') :
                attribute_dict['lower_bounds'] = bound.get('lower')
                attribute_dict['upper_bounds'] = bound.get('upper')
            
            tags_attribute = []
            for tag_attribute in attribute.find('tags').findall('tag'):
                tag_attribute_dict = {}
                tag_attribute_dict['name'] = tag_attribute.get('name')
                tag_attribute_dict['value'] = tag_attribute.get('value')
                tags_attribute.append(tag_attribute_dict)
            attribute_dict['tags_attribute'] = tags_attribute
            attributes.append(attribute_dict)
        datatype_dict['attributes'] = attributes
    
    return datatype_dict


def _get_enumeration(elem):
    enum_dict = {}
    enum_dict["name"] = elem.get('name')
    enum_dict["ID"] = elem.get('{http://schema.omg.org/spec/XMI/2.1}idref')
    enum_dict["type"] = elem.get('{http://schema.omg.org/spec/XMI/2.1}type')
    enum_dict["package"] = elem.find('model').get('package')
    
    tags = []
    for tag in elem.find('tags').findall('tag'):
        tag_dict = {}
        tag_dict["name"] = tag.get('name')
        tag_dict["value"] = tag.get('value')
        tags.append(tag_dict)
    enum_dict['tags']= tags
    
    attributes = []
    if elem.find('attributes'):
        for attribute in elem.find("attributes").findall('attribute'):
            name = attribute.get('name')
            attributes.append(name)
        enum_dict["categories"] = attributes
    
    return enum_dict


def _get_elements(root):
    elements = []
    for elem in root[2][0].iter('element'):
        if elem.get('{http://schema.omg.org/spec/XMI/2.1}type') == 'uml:Package':
            elements.append(_get_package(elem))
        elif elem.get('{http://schema.omg.org/spec/XMI/2.1}type') == 'uml:Class':
            elements.append(_get_class(elem))
        elif elem.get('{http://schema.omg.org/spec/XMI/2.1}type') == 'uml:DataType':
            elements.append(_get_datatype(elem))
        elif elem.get('{http://schema.omg.org/spec/XMI/2.1}type') == 'uml:Enumeration':
            elements.append(_get_enumeration(elem))
        else:
            print(f"ERROR: {elem.tag}")
    
    return elements


def _get_connector(connector):
    connector_dict = {}
    
    connector_dict['source_name'] = connector.find('source').find('model').get('name')
    connector_dict['target_name'] = connector.find('target').find('model').get('name')
    connector_dict['relationship'] = connector.find('properties').get('ea_type')
    
    connector_dict['lb'] = connector.find('labels').get('lb')
    connector_dict['lt'] = connector.find('labels').get('lt')
    connector_dict['rb'] = connector.find('labels').get('rb')
    connector_dict['rt'] = connector.find('labels').get('rt')
    
    tags = []
    for tag in connector.find('tags').findall('tag'):
        tag_dict = {}
        tag_dict["name"] = tag.get('name')
        tag_dict["value"] = tag.get('value')
        tags.append(tag_dict)
    connector_dict['tags']= tags

    tags_source = []
    for tag in connector.find('source').find('tags').findall('tag'):
        tag_source_dict = {}
        tag_source_dict['name'] = tag.get('name')
        tag_source_dict['value'] = tag.get('value')
        tags_source.append(tag_source_dict)
    connector_dict['tags_source'] = tags_source
    
    tags_target = []
    for tag in connector.find('target').find('tags').findall('tag'):
        tag_target_dict = {}
        tag_target_dict['name'] = tag.get('name')
        tag_target_dict['value'] = tag.get('value')
        tags_target.append(tag_target_dict)
    connector_dict['tags_target'] = tags_target
    
    
    return connector_dict


def _get_connectors(root):
    connectors = []
    for connector in root.iter('connector'):
        connectors.append(_get_connector(connector))
    
    return connectors


### IMPORTANT: For export purposes later on, make sure original element order is respected
def _get_xml_data(root):
    data_model = {}
    data_model["elements"] = _get_elements(root)
    data_model["connectors"] = _get_connectors(root)
    
    return data_model


def _xml_to_json(bytes_data):
    tree = ET.parse(bytes_data)
    root = tree.getroot()
    json_data = _get_xml_data(root)
    return json_data


def _generate_id():
        random_uuid = str(uuid.uuid4()).upper().replace('-', '_')  
        return f"EAID_{random_uuid}"  


# add generated package to the model for model created classes
def _add_generated_package(json_data):
    root_model_id = json_data["elements"][0]["ID"]
    st.session_state["root_model_id"] = root_model_id
    st.session_state["generated_package_id"] = _generate_id()

    json_data["elements"].append({
      "name": "Generated",
      "ID": st.session_state["generated_package_id"],
      "type": "uml:Package",
      "package": st.session_state["root_model_id"],
      "tags": []
    })
    
    return json_data


# handles the import of the XMI
def import_xml():
    bytes_data = BytesIO(st.session_state["uploaded_file"].read())
    json_data = _xml_to_json(bytes_data)
    json_data = _add_generated_package(json_data)
    
    return json_data

