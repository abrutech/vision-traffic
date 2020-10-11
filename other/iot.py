import paho.mqtt.publish as publish


class MQTT_Client:
    def __init__(self,
                 channel_id="878088",
                 api_key="PXVQOXHYD85JQ4F7",
                 mode=2,
                 mqtt_host="mqtt.thingspeak.com"):
        self.channel_id = channel_id
        self.api_key = api_key

        self.topic = "channels/" + self.channel_id + "/publish/" + self.api_key

        self.mqtt_host = mqtt_host
        self.modes = ['UnsecuredTCP', 'UnsecuredWebsockets', 'SSLWebsockets']

        if self.modes[mode] == 'UnsecuredTCP':
            self.transport = "tcp"
            self.port = 1883
            self.TLS = None
        elif self.modes[mode] == 'UnsecuredWebsockets':
            self.transport = "websockets"
            self.port = 80
            self.TLS = None
        elif self.modes[mode] == 'SSLWebsockets':
            import ssl
            self.transport = "websockets"
            self.TLS = {'ca_certs': "/etc/ssl/certs/ca-certificates.crt",
                        'tls_version': ssl.PROTOCOL_TLSv1}
            self.port = 443
        else:
            print('Incorrect mode')

    def publish(self, data_list):
        payload = ''
        for i, data in enumerate(data_list):
            if data is None:
                continue
            payload += "field" + str(i+1) + '=' + str(data) + '&'
        payload = payload[:-1]
        # print(payload)
        try:
            publish.single(self.topic,
                           payload=payload,
                           hostname=self.mqtt_host,
                           port=self.port,
                           tls=self.TLS,
                           transport=self.transport)
        except:
            print("There was an error while publishing the data.")
