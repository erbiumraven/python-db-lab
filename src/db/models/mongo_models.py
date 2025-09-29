import mongoengine as me


class Shipment(me.EmbeddedDocument):
    shipment_date = me.DateField(required=True)


class Order(me.EmbeddedDocument):
    order_date = me.DateField(required=True)
    shipments = me.EmbeddedDocumentListField(Shipment)


class Customer(me.Document):
    customer_id = me.IntField(required=True)
    customer_name = me.StringField(required=True)
    orders = me.EmbeddedDocumentListField(Order)

    meta = {"collection": "customers"}
