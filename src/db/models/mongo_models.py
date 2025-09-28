import mongoengine as me


class Shipment(me.EmbeddedDocument):
    shipment_id = me.IntField(required=True)
    shipment_date = me.DateField()


class Order(me.EmbeddedDocument):
    order_id = me.IntField(required=True)
    order_date = me.DateField()
    shipments = me.EmbeddedDocumentListField(Shipment)


class Customer(me.Document):
    customer_id = me.IntField(required=True)
    customer_name = me.StringField(required=True)
    orders = me.EmbeddedDocumentListField(Order)

    meta = {"collection": "customers"}
