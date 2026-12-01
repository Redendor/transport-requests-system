from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('SOLICITANTE', 'Solicitante'),
        ('CONTROLADOR', 'Controlador'),
        ('ADMINISTRADOR', 'Administrador'),
    ]
    department = models.CharField(max_length=100, verbose_name="Departamento", blank=True, null=True)
    cost_center = models.CharField(max_length=50, verbose_name="Centro de Custo", blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='SOLICITANTE', verbose_name="Cargo")

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.username})"

class BaseOperationRequest(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pendente'),
        ('WAITING_OWNER', 'Aguardando Solicitante'),
        ('APPROVED', 'Aprovado'),
        ('IN_TRANSIT', 'Em Trânsito'),
        ('COMPLETED', 'Concluído'),
        ('REJECTED', 'Rejeitado'),
        ('CANCELED', 'Cancelado'),
    ]

    requester = models.ForeignKey('transport.CustomUser', on_delete=models.CASCADE, verbose_name="Solicitante")
    origin = models.CharField(max_length=200, verbose_name="Origem", blank=True, null=True)
    destination = models.CharField(max_length=200, verbose_name="Destino", blank=True, null=True)
    travel_date = models.DateTimeField(verbose_name="Data/Hora da Viagem", blank=True, null=True)
    reason = models.TextField(verbose_name="Observações", blank=True, null=True)

    contact_pickup_name = models.CharField(max_length=100, verbose_name="Contato para Coleta", blank=True, null=True)
    contact_pickup_phone = models.CharField(max_length=50, verbose_name="Telefone para Coleta", blank=True, null=True)
    cost_center = models.CharField(max_length=100, verbose_name="Centro de Custo (OS / Diagrama de Rede)", blank=True, null=True)

    origin_company = models.CharField(max_length=200, verbose_name="Empresa Origem (Razão Social)", blank=True, null=True)
    origin_cep = models.CharField(max_length=20, verbose_name="CEP Origem", blank=True, null=True)
    origin_street = models.CharField(max_length=200, verbose_name="Logradouro Origem", blank=True, null=True)
    origin_number = models.CharField(max_length=50, verbose_name="Número Origem", blank=True, null=True)
    origin_neighborhood = models.CharField(max_length=100, verbose_name="Bairro Origem", blank=True, null=True)

    initial_quote_value = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Valor Orçado Inicial (R$)", blank=True, null=True)
    obtained_quote_value = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Valor Orçado Obtido (R$)", blank=True, null=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', verbose_name="Status")
    rejection_reason = models.TextField(verbose_name="Motivo da Negação/Rejeição", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Data de Criação")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Última Atualização")

    class Meta:
        abstract = True


class TransportRequest(BaseOperationRequest):
    REQUEST_TYPE_CHOICES = [
        ('FRACIONADO', 'Transporte Fracionado'),
        ('DEDICADO', 'Transporte Dedicado'),
        ('FROTA', 'Transporte Frota Própria'),
    ]

    request_type = models.CharField(max_length=20, choices=REQUEST_TYPE_CHOICES, default='DEDICADO', verbose_name="Tipo de Solicitação")

    # Common Fields (Transport specific delivery & schedule)
    vehicle_type = models.CharField(max_length=100, verbose_name="Tipo de Veículo", blank=True, null=True)
    contact_delivery_name = models.CharField(max_length=100, verbose_name="Contato para Entrega", blank=True, null=True)
    contact_delivery_phone = models.CharField(max_length=50, verbose_name="Telefone para Entrega", blank=True, null=True)
    load_unload_time = models.CharField(max_length=100, verbose_name="Horário para Carga/Descarga", blank=True, null=True)

    # Existing fields
    truck_type = models.CharField(max_length=100, verbose_name="Tipo de Caminhão", blank=True, null=True)
    cargo_size = models.CharField(max_length=100, verbose_name="Tamanho da Carga", blank=True, null=True)
    value = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Valor do Material", blank=True, null=True)

    # New Fields for dimensions, companies, carrier and delivery date
    # (These single cargo fields are kept for retrocompatibility but CargoItem will be used)
    cargo_height = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Altura da Carga (m)", blank=True, null=True)
    cargo_width = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Largura da Carga (m)", blank=True, null=True)
    cargo_length = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Comprimento da Carga (m)", blank=True, null=True)
    cargo_weight = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Peso da Carga (kg)", blank=True, null=True)

    destination_company = models.CharField(max_length=200, verbose_name="Empresa Destino (Razão Social)", blank=True, null=True)
    destination_cep = models.CharField(max_length=20, verbose_name="CEP Destino", blank=True, null=True)
    destination_street = models.CharField(max_length=200, verbose_name="Logradouro Destino", blank=True, null=True)
    destination_number = models.CharField(max_length=50, verbose_name="Número Destino", blank=True, null=True)
    destination_neighborhood = models.CharField(max_length=100, verbose_name="Bairro Destino", blank=True, null=True)

    carrier = models.CharField(max_length=100, verbose_name="Transportadora", blank=True, null=True)
    delivery_date = models.DateTimeField(verbose_name="Data/Hora de Entrega", blank=True, null=True)

    lis_number = models.CharField(max_length=100, verbose_name="Número de Registro LIS", blank=True, null=True)
    driver_name = models.CharField(max_length=100, verbose_name="Motorista", blank=True, null=True)

    def __str__(self):
        return f"{self.requester.first_name} - {self.origin} para {self.destination} ({self.status})"


class CraneRequest(BaseOperationRequest):
    request_type = models.CharField(max_length=20, default='GUINDASTE', verbose_name="Tipo de Solicitação")
    equipment_type = models.CharField(max_length=50, verbose_name="Tipo de Equipamento", blank=True, null=True)
    equipment_capacity = models.CharField(max_length=50, verbose_name="Capacidade do Equipamento (TON)", blank=True, null=True)
    crane_details = models.TextField(verbose_name="Detalhes Guindaste", blank=True, null=True)
    total_volume = models.CharField(max_length=100, verbose_name="Volume", blank=True, null=True)
    total_weight = models.CharField(max_length=100, verbose_name="Peso Total", blank=True, null=True)
    equipment_value = models.DecimalField(max_digits=14, decimal_places=2, verbose_name="Valor do Equipamento Içado (R$)", blank=True, null=True)
    quote_attachment = models.FileField(upload_to='quotes/', verbose_name="Anexo de Orçamento", blank=True, null=True)

    def __str__(self):
        return f"Remoção #{self.id} - {self.equipment_type or 'Guindaste/Munck'} ({self.status})"


class CraneAttachment(models.Model):
    crane_request = models.ForeignKey(CraneRequest, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='attachments/', verbose_name="Arquivo")
    title = models.CharField(max_length=255, verbose_name="Título/Descrição", blank=True, null=True)
    uploaded_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Anexo de Remoção #{self.crane_request.id} - {self.title or self.file.name}"

class CargoItem(models.Model):
    transport_request = models.ForeignKey(TransportRequest, on_delete=models.CASCADE, related_name='cargo_items')
    description = models.CharField(max_length=255, verbose_name="Descrição (Opcional)", blank=True, null=True)
    height = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Altura (cm)", blank=True, null=True)
    width = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Largura (cm)", blank=True, null=True)
    length = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Comprimento (cm)", blank=True, null=True)
    weight = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Peso (kg)", blank=True, null=True)
    
    def __str__(self):
        return f"Carga de {self.transport_request.id}"

class TransportAttachment(models.Model):
    transport_request = models.ForeignKey(TransportRequest, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='attachments/', verbose_name="Arquivo")
    title = models.CharField(max_length=255, verbose_name="Título/Descrição", blank=True, null=True)
    uploaded_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Anexo de {self.transport_request.id} - {self.title or self.file.name}"

class JointRequest(models.Model):
    transport_request = models.ForeignKey('transport.TransportRequest', on_delete=models.CASCADE, related_name='joint_requests', verbose_name="Rota Principal")
    requester = models.ForeignKey('transport.CustomUser', on_delete=models.CASCADE, verbose_name="Solicitante Conjunto")
    reason = models.TextField(verbose_name="Motivo/Descrição Conjunta")
    
    # New Joint Request Fields
    departure_time = models.CharField(max_length=100, verbose_name="Horário de Saída", blank=True, null=True)
    cargo_type = models.CharField(max_length=100, verbose_name="Tipo de Carga", blank=True, null=True)
    total_weight = models.CharField(max_length=100, verbose_name="Peso Total", blank=True, null=True)
    cargo_ready = models.BooleanField(default=False, verbose_name="Carga Pronta no Horário")
    
    status = models.CharField(max_length=20, choices=TransportRequest.STATUS_CHOICES, default='WAITING_OWNER', verbose_name="Status")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Data de Criação")

    def __str__(self):
        return f"Carona/Pacote de {self.requester.first_name} na Rota {self.transport_request.id}"
