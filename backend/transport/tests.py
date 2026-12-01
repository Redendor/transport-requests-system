import re
from django.core import mail
from django.test import TestCase, override_settings
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework import status

from .email_service import get_default_carrier_email, send_carrier_dispatch_email
from .models import CargoItem, CraneRequest, TransportRequest

from .domain.entities import (
    CargoItemEntity,
    CraneRequestEntity,
    TransportRequestEntity,
    UserEntity,
)
from .infrastructure.repositories.django_crane_request_repository import DjangoCraneRequestRepository
from .infrastructure.repositories.django_user_repository import DjangoUserRepository
from .infrastructure.repositories.django_transport_request_repository import DjangoTransportRequestRepository
from .application.services.payload_cleaner import (
    BasePayloadCleaner,
    CranePayloadCleaner,
    TransportPayloadCleaner,
)
from .application.use_cases.crane_request_use_cases import (
    CreateCraneRequestUseCase,
    ListCraneRequestsUseCase,
    UpdateCraneRequestUseCase,
)
from .application.use_cases.user_use_cases import CreateUserUseCase, ListUsersUseCase
from .application.use_cases.transport_request_use_cases import (
    CreateTransportRequestUseCase,
    UpdateTransportRequestUseCase,
    VerifyLisUseCase,
)
from .application.dtos import CreateUserDTO

User = get_user_model()

class CleanArchitectureDomainTests(TestCase):
    def test_user_entity_roles(self):
        admin = UserEntity(username='admin', role='ADMINISTRADOR')
        requester = UserEntity(username='user', role='SOLICITANTE')

        self.assertTrue(admin.is_admin())
        self.assertTrue(admin.is_controller())
        self.assertFalse(requester.is_admin())
        self.assertFalse(requester.is_controller())

    def test_transport_request_entity_email_dispatch_rules(self):
        req = TransportRequestEntity(
            status='APPROVED',
            request_type='FRACIONADO'
        )
        self.assertTrue(req.can_dispatch_carrier_email())

        req_pending = TransportRequestEntity(
            status='PENDING',
            request_type='FRACIONADO'
        )
        self.assertFalse(req_pending.can_dispatch_carrier_email())

        req_dedicado = TransportRequestEntity(
            status='APPROVED',
            request_type='DEDICADO'
        )
        self.assertFalse(req_dedicado.can_dispatch_carrier_email())

class CleanArchitectureUseCaseTests(TestCase):
    def setUp(self):
        self.user_repo = DjangoUserRepository()
        self.transport_repo = DjangoTransportRequestRepository()
        self.admin_user_model = User.objects.create_superuser('admin', 'admin@example.com', 'pass123', role='ADMINISTRADOR')
        self.admin_entity = self.user_repo.get_by_id(self.admin_user_model.id)

    def test_create_user_use_case(self):
        use_case = CreateUserUseCase(self.user_repo)
        dto = CreateUserDTO(
            username='solicitante1',
            email='user1@test.com',
            password='secretpassword',
            first_name='João',
            last_name='Silva',
            role='SOLICITANTE'
        )
        success, entity = use_case.execute(self.admin_entity, dto)
        self.assertTrue(success)
        self.assertEqual(entity.username, 'solicitante1')
        self.assertEqual(entity.role, 'SOLICITANTE')

    def test_create_transport_request_use_case(self):
        use_case = CreateTransportRequestUseCase(self.transport_repo)
        req_data = {
            'requester': self.admin_user_model.id,
            'request_type': 'FRACIONADO',
            'origin': 'Fábrica A',
            'destination': 'Cliente B',
            'status': 'PENDING'
        }
        cargo_json = '[{"description": "Motor Elétrico", "weight": "150.50"}]'
        entity = use_case.execute(request_data=req_data, cargo_items_raw=cargo_json)

        self.assertIsNotNone(entity.id)
        self.assertEqual(entity.origin, 'Fábrica A')
        self.assertEqual(len(entity.cargo_items), 1)
        self.assertEqual(entity.cargo_items[0].description, 'Motor Elétrico')

class APIIntegrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('testuser', 'test@test.com', 'pass123', role='ADMINISTRADOR')
        self.client.force_authenticate(user=self.user)

    def test_api_root_and_health_endpoints(self):
        root_res = self.client.get('/')
        self.assertEqual(root_res.status_code, status.HTTP_200_OK)
        self.assertEqual(root_res.json()['service'], 'transport-requests-system')

        health_res = self.client.get('/health/')
        self.assertEqual(health_res.status_code, status.HTTP_200_OK)
        self.assertEqual(health_res.json()['status'], 'ok')

    def test_list_transport_requests_api(self):
        response = self.client.get('/api/transport/requests/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_transport_request_api(self):
        payload = {
            'requester': self.user.id,
            'request_type': 'DEDICADO',
            'origin': 'Jaraguá do Sul',
            'destination': 'Sertãozinho',
            'reason': 'Envio de componente crítico'
        }
        response = self.client.post('/api/transport/requests/', payload)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['origin'], 'Jaraguá do Sul')

    def test_reopen_transport_request_api(self):
        # Create an approved request
        payload = {
            'requester': self.user.id,
            'request_type': 'FRACIONADO',
            'origin': 'Blumenau',
            'destination': 'Joinville',
            'status': 'APPROVED'
        }
        res_create = self.client.post('/api/transport/requests/', payload)
        req_id = res_create.data['id']
        self.assertEqual(res_create.data['status'], 'APPROVED')

        # Reopen request (change status back to PENDING)
        res_patch = self.client.patch(f'/api/transport/requests/{req_id}/', {'status': 'PENDING'})
        self.assertEqual(res_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(res_patch.data['status'], 'PENDING')


class SharedSolidServicesTests(TestCase):
    def test_payload_cleaners_liskov_and_specialization(self):
        cleaners = [BasePayloadCleaner(), TransportPayloadCleaner(), CranePayloadCleaner()]
        for cleaner in cleaners:
            cleaned = cleaner.clean({
                'origin': '',
                'initial_quote_value': '',
                'attachments': ['dummy.pdf'],
                'status': 'PENDING',
            })
            self.assertIsNone(cleaned['origin'])
            self.assertIsNone(cleaned['initial_quote_value'])
            self.assertNotIn('attachments', cleaned)
            self.assertEqual(cleaned['status'], 'PENDING')

        transport_cleaned = TransportPayloadCleaner().clean({
            'cargo_items': '[]',
            'lis_number': '',
            'driver_name': '',
            'value': '',
        })
        self.assertNotIn('cargo_items', transport_cleaned)
        self.assertIsNone(transport_cleaned['lis_number'])
        self.assertIsNone(transport_cleaned['driver_name'])
        self.assertIsNone(transport_cleaned['value'])

        crane_cleaned = CranePayloadCleaner().clean({
            'equipment_type': '',
            'equipment_capacity': '',
            'equipment_value': '',
            'crane_details': '',
        })
        self.assertIsNone(crane_cleaned['equipment_type'])
        self.assertIsNone(crane_cleaned['equipment_capacity'])
        self.assertIsNone(crane_cleaned['equipment_value'])
        self.assertIsNone(crane_cleaned['crane_details'])


class TransportLisUseCaseTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('lisuser', 'lis@test.com', 'pass123')
        self.repo = DjangoTransportRequestRepository()
        self.use_case = VerifyLisUseCase(self.repo)

    def test_verify_lis_validation_and_duplicate_check(self):
        code_empty, res_empty = self.use_case.execute('')
        self.assertEqual(code_empty, 400)
        self.assertFalse(res_empty['valid'])

        code_alpha, res_alpha = self.use_case.execute('ABC')
        self.assertEqual(code_alpha, 400)
        self.assertFalse(res_alpha['valid'])

        code_free, res_free = self.use_case.execute('123456')
        self.assertEqual(code_free, 200)
        self.assertTrue(res_free['valid'])
        self.assertFalse(res_free['already_used'])
        self.assertEqual(res_free['lis_number'], '123456')

        req = TransportRequest.objects.create(
            requester=self.user,
            request_type='FRACIONADO',
            lis_number='123456',
            status='APPROVED',
        )

        code_dup, res_dup = self.use_case.execute('LIS-123456')
        self.assertEqual(code_dup, 200)
        self.assertTrue(res_dup['already_used'])
        self.assertEqual(res_dup['request_id'], req.id)

        code_self, res_self = self.use_case.execute('123456', exclude_id=req.id)
        self.assertEqual(code_self, 200)
        self.assertFalse(res_self['already_used'])


class CraneDomainAndUseCaseTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('craneuser', 'crane@test.com', 'pass123', role='CONTROLADOR')
        self.user_entity = DjangoUserRepository().get_by_id(self.user.id)
        self.repo = DjangoCraneRequestRepository()

    def test_crane_entity_helpers(self):
        munck = CraneRequestEntity(equipment_type='Caminhão Munck 15t', initial_quote_value=3500.0)
        guindaste = CraneRequestEntity(equipment_type='Guindaste 80t')

        self.assertTrue(munck.is_munck())
        self.assertTrue(munck.has_quote_info())
        self.assertFalse(guindaste.is_munck())
        self.assertFalse(guindaste.has_quote_info())

    def test_crane_create_list_and_update_use_cases(self):
        create_uc = CreateCraneRequestUseCase(self.repo)
        list_uc = ListCraneRequestsUseCase(self.repo)
        update_uc = UpdateCraneRequestUseCase(self.repo)

        created = create_uc.execute(
            request_data={
                'origin': 'Unidade Norte',
                'equipment_type': 'Munck',
                'equipment_capacity': '20',
                'initial_quote_value': '4500.00',
            },
            executing_user=self.user_entity,
        )
        self.assertIsNotNone(created.id)
        self.assertEqual(created.request_type, 'GUINDASTE')
        self.assertEqual(created.equipment_type, 'Munck')

        all_cranes = list_uc.execute()
        munck_only = list_uc.execute(equipment_type='munck')
        guindaste_only = list_uc.execute(equipment_type='guindaste')
        self.assertEqual(len(all_cranes), 1)
        self.assertEqual(len(munck_only), 1)
        self.assertEqual(len(guindaste_only), 0)

        updated = update_uc.execute(
            request_id=created.id,
            request_data={'status': 'APPROVED', 'obtained_quote_value': '3900.00'},
            partial=True,
            executing_user=self.user_entity,
        )
        self.assertEqual(updated.status, 'APPROVED')
        self.assertEqual(updated.obtained_quote_value, 3900.0)


class CraneAPIIntegrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user('craneadmin', 'craneadmin@test.com', 'pass123', role='ADMINISTRADOR')
        self.client.force_authenticate(user=self.user)

    def test_crane_requests_endpoint_crud_and_filter(self):
        create_res = self.client.post('/api/transport/crane-requests/', {
            'requester': self.user.id,
            'origin': 'Fábrica Guindaste',
            'destination': 'Fábrica Guindaste',
            'equipment_type': 'Guindaste',
            'equipment_capacity': '100',
            'initial_quote_value': '8000.00',
        })
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        crane_id = create_res.data['id']
        self.assertEqual(CraneRequest.objects.count(), 1)
        self.assertEqual(TransportRequest.objects.count(), 0)

        list_res = self.client.get('/api/transport/crane-requests/')
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_res.data), 1)

        filter_empty = self.client.get('/api/transport/crane-requests/?equipment_type=Munck')
        self.assertEqual(filter_empty.status_code, status.HTTP_200_OK)
        self.assertEqual(len(filter_empty.data), 0)

        patch_res = self.client.patch(f'/api/transport/crane-requests/{crane_id}/', {
            'status': 'APPROVED',
            'obtained_quote_value': '7200.00',
        })
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data['status'], 'APPROVED')
        self.assertEqual(float(patch_res.data['obtained_quote_value']), 7200.0)

    def test_legacy_requests_endpoint_retrocompatibility_for_guindaste(self):
        legacy_post = self.client.post('/api/transport/requests/', {
            'requester': self.user.id,
            'request_type': 'GUINDASTE',
            'origin': 'Operação Legada',
            'destination': 'Operação Legada',
            'equipment_type': 'Munck',
            'equipment_capacity': '15',
        })
        self.assertEqual(legacy_post.status_code, status.HTTP_201_CREATED)
        crane_id = legacy_post.data['id']
        self.assertEqual(CraneRequest.objects.count(), 1)
        self.assertEqual(TransportRequest.objects.count(), 0)

        legacy_list = self.client.get('/api/transport/requests/?system=guindaste')
        self.assertEqual(legacy_list.status_code, status.HTTP_200_OK)
        self.assertEqual(len(legacy_list.data), 1)
        self.assertEqual(legacy_list.data[0]['id'], crane_id)

        legacy_patch = self.client.patch(f'/api/transport/requests/{crane_id}/', {
            'status': 'COMPLETED',
        })
        self.assertEqual(legacy_patch.status_code, status.HTTP_200_OK)
        self.assertEqual(legacy_patch.data['status'], 'COMPLETED')


class EmailServiceTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='emailtester',
            email='solicitante@example.com',
            password='pass123',
            first_name='Carlos',
            last_name='Silva',
            department='Engenharia',
            cost_center='CC-USER-999',
        )

    def test_get_default_carrier_email(self):
        expected_carriers = [
            'Conecta São Paulo',
            'Conecta Sertãozinho',
            'Conecta Piracicaba',
            'Conecta',
            'TransJoi',
            'Rodonaves',
        ]
        for carrier in expected_carriers:
            with self.subTest(carrier=carrier):
                self.assertEqual(get_default_carrier_email(carrier), 'dispatch@carrier-example.com')

        self.assertEqual(get_default_carrier_email('Desconhecida'), '')
        self.assertEqual(get_default_carrier_email(''), '')
        self.assertEqual(get_default_carrier_email(None), '')

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_send_carrier_dispatch_email_layout_logo_cost_center_and_addresses(self):
        req = TransportRequest.objects.create(
            requester=self.user,
            request_type='FRACIONADO',
            carrier='Conecta Sertãozinho',
            origin='Sertãozinho - SP',
            origin_company='Planta Alpha',
            origin_street='Rod. Armando de Salles Oliveira',
            origin_number='Km 338',
            origin_neighborhood='Distrito Industrial',
            origin_cep='14175-000',
            destination='Jaraguá do Sul - SC',
            destination_company='Planta Beta',
            destination_street='Av. Prefeito Waldemar Grubba',
            destination_number='3300',
            destination_neighborhood='Vila Lalau',
            destination_cep='89256-900',
            travel_date=timezone.now(),
            cost_center='OS-2026-4455 / DN-987',
            reason='Coletar na portaria 2 com nota fiscal.',
            value='12500.50',
            contact_pickup_name='Maria',
            contact_pickup_phone='16-99999-0000',
            status='APPROVED',
        )
        CargoItem.objects.create(
            transport_request=req,
            description='Caixa Madeira',
            height='80.00',
            width='60.00',
            length='100.00',
            weight='120.00',
        )

        ok, msg_text = send_carrier_dispatch_email(
            req,
            to_emails='dispatch@carrier-example.com',
            custom_notes='Agendar janela às 14h.',
        )

        self.assertTrue(ok, msg_text)
        self.assertEqual(len(mail.outbox), 1)
        sent = mail.outbox[0]
        self.assertEqual(sent.message().get_content_type(), 'multipart/related')

        html_alternatives = [body for body, mimetype in sent.alternatives if mimetype == 'text/html']
        self.assertEqual(len(html_alternatives), 1)
        html = html_alternatives[0]

        # 1. Logo inline e ausência de Corp Logistics no cabeçalho
        self.assertIn('src="cid:brand_logo"', html)
        self.assertNotIn('Corp Logistics\n', html)
        self.assertNotIn('Corporate Group', html)
        self.assertNotIn('Corp Logistics', html.split('Sistema de Gerenciamento')[0])

        from email.mime.image import MIMEImage
        image_attachments = [att for att in sent.attachments if isinstance(att, MIMEImage)]
        self.assertEqual(len(image_attachments), 1)
        self.assertEqual(image_attachments[0].get('Content-ID'), '<brand_logo>')
        self.assertIn('inline', image_attachments[0].get('Content-Disposition', ''))

        # 2. C.c/OS/Diagrama de Rede exclusivo de req.cost_center (sem req.reason e sem requester.cost_center)
        self.assertIn('C.c/OS/Diagrama de Rede:', html)
        cc_row_match = re.search(
            r'<th[^>]*>C\.c/OS/Diagrama de Rede:</th>\s*<td[^>]*>(.*?)</td>',
            html,
            re.DOTALL,
        )
        self.assertIsNotNone(cc_row_match)
        cc_cell_content = cc_row_match.group(1).strip()
        self.assertEqual(cc_cell_content, 'OS-2026-4455 / DN-987')
        self.assertNotIn('Coletar na portaria 2', cc_cell_content)
        self.assertNotIn('CC-USER-999', cc_cell_content)
        self.assertIn('C.c/OS/Diagrama de Rede: OS-2026-4455 / DN-987', sent.body)

        # 3. Endereços completos nas colunas Origem e Destino, e ausentes na obs-box
        origin_addr = 'Rod. Armando de Salles Oliveira, Km 338, Distrito Industrial, 14175-000'
        dest_addr = 'Av. Prefeito Waldemar Grubba, 3300, Vila Lalau, 89256-900'
        self.assertIn('Empresa / Cidade / Endereço', html)

        tbody_match = re.search(r'<tbody>(.*?)</tbody>', html, re.DOTALL)
        self.assertIsNotNone(tbody_match)
        tbody_html = tbody_match.group(1)
        self.assertIn('Sertãozinho - SP (Planta Alpha)', tbody_html)
        self.assertIn(origin_addr, tbody_html)
        self.assertIn('Jaraguá do Sul - SC (Planta Beta)', tbody_html)
        self.assertIn(dest_addr, tbody_html)

        self.assertIn(origin_addr, sent.body)
        self.assertIn(dest_addr, sent.body)

        obs_match = re.search(r'<div class="obs-box">(.*?)</div>\s*<div style="margin-top: 20px;', html, re.DOTALL)
        self.assertIsNotNone(obs_match)
        obs_html = obs_match.group(1)
        self.assertNotIn('Endereço Coleta:', obs_html)
        self.assertNotIn('Endereço Entrega:', obs_html)
        self.assertNotIn(origin_addr, obs_html)
        self.assertNotIn(dest_addr, obs_html)
        self.assertIn('<b>Instruções:</b> Coletar na portaria 2 com nota fiscal.', obs_html)
        self.assertIn('<b>Observação Adicional:</b> Agendar janela às 14h.', obs_html)


class DatabaseAndPyMySQLConfigTests(TestCase):
    def test_database_config_defaults_to_sqlite_when_unset(self):
        import os
        from pathlib import Path
        from unittest.mock import patch
        from core.settings import get_database_config

        clean_env = {k: v for k, v in os.environ.items() if not k.startswith('DB_')}
        with patch.dict(os.environ, clean_env, clear=True):
            cfg = get_database_config(base_dir=Path('/tmp/project'))

        self.assertEqual(cfg['ENGINE'], 'django.db.backends.sqlite3')
        self.assertEqual(cfg['NAME'], Path('/tmp/project') / 'db.sqlite3')

    def test_database_config_selects_mariadb_for_mysql_and_mariadb_engines(self):
        import os
        from unittest.mock import patch
        from core.settings import get_database_config

        for engine_val in ('mysql', 'mariadb', ' MariaDB ', 'django.db.backends.mysql'):
            with self.subTest(DB_ENGINE=engine_val):
                env = {
                    'DB_ENGINE': engine_val,
                    'DB_NAME': 'transport_db',
                    'DB_USER': 'transport_user',
                    'DB_PASSWORD': 'secret',
                    'DB_HOST': '127.0.0.1',
                    'DB_PORT': '3307',
                    'DB_CONN_MAX_AGE': '120',
                }
                with patch.dict(os.environ, env, clear=False):
                    cfg = get_database_config()

                self.assertEqual(cfg['ENGINE'], 'django.db.backends.mysql')
                self.assertEqual(cfg['NAME'], 'transport_db')
                self.assertEqual(cfg['USER'], 'transport_user')
                self.assertEqual(cfg['PASSWORD'], 'secret')
                self.assertEqual(cfg['HOST'], '127.0.0.1')
                self.assertEqual(cfg['PORT'], '3307')
                self.assertEqual(cfg['CONN_MAX_AGE'], 120)
                self.assertEqual(cfg['OPTIONS']['charset'], 'utf8mb4')
                self.assertEqual(
                    cfg['OPTIONS']['init_command'],
                    "SET sql_mode='STRICT_TRANS_TABLES'",
                )

    def test_pymysql_hook_configures_version_and_installs_mysqldb_shim(self):
        from types import SimpleNamespace
        import core

        installed = {'called': False}

        def fake_install():
            installed['called'] = True

        fake_pymysql = SimpleNamespace(
            version_info=(1, 1, 0, 'final', 0),
            __version__='1.1.0',
            install_as_MySQLdb=fake_install,
        )

        result = core.configure_pymysql(fake_pymysql)
        self.assertTrue(result)
        self.assertTrue(installed['called'])
        self.assertEqual(fake_pymysql.version_info, (2, 2, 1, 'final', 0))
        self.assertEqual(fake_pymysql.__version__, '2.2.1')

        try:
            import pymysql
        except ImportError:
            self.assertFalse(core.configure_pymysql())
        else:
            self.assertTrue(core.configure_pymysql())
            self.assertGreaterEqual(pymysql.version_info, (2, 2, 1))
