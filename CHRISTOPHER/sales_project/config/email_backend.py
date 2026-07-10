import ssl
import certifi
from django.core.mail.backends.smtp import EmailBackend as SMTPBackend


class CertifiSMTPBackend(SMTPBackend):
    """
    Backend de correo idéntico al de Django, pero usando la lista de
    certificados de 'certifi' en vez del almacén de Windows (que a veces
    tiene certificados mal formados por antivirus con inspección SSL,
    causando el error 'CERTIFICATE_VERIFY_FAILED').
    """
    def open(self):
        if self.connection:
            return False
        try:
            self.connection = self.connection_class(self.host, self.port, timeout=self.timeout)
            if self.use_tls:
                context = ssl.create_default_context(cafile=certifi.where())
                self.connection.starttls(context=context)
            if self.username and self.password:
                self.connection.login(self.username, self.password)
            return True
        except OSError:
            if not self.fail_silently:
                raise