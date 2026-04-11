import json
from datetime import date, datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.test import Client, TestCase
from django.urls import reverse

from clinic.models import Appointment, ContactMessage, Doctor, Service, ServiceBranch
from clinic.service_groups import build_service_groups
from clinic.slots import available_slots


class ClinicSmokeTests(TestCase):
    def test_index_ok(self):
        r = Client().get('/')
        self.assertEqual(r.status_code, 200)

    def test_contact_get_ok(self):
        r = Client().get('/contact/')
        self.assertEqual(r.status_code, 200)

    def test_book_prefills_service_from_query(self):
        svc = Service.objects.create(
            name='Чистка',
            description='',
            price=3500,
            duration_minutes=45,
        )
        r = Client().get(reverse('clinic:book'), {'service': str(svc.pk)})
        self.assertEqual(r.status_code, 200)
        self.assertIn(f'<option value="{svc.pk}" selected', r.content.decode())

    def test_book_prefills_doctor_from_query(self):
        doc = Doctor.objects.create(
            last_name='Иванов',
            first_name='Иван',
            is_active=True,
        )
        r = self.client.get(reverse('clinic:book'), {'doctor': str(doc.pk)})
        self.assertEqual(r.status_code, 200)
        self.assertIn(f'<option value="{doc.pk}" selected', r.content.decode())

    def test_consultation_quick_ok(self):
        url = reverse('clinic:consultation_quick')
        r = Client().post(
            url,
            data=json.dumps(
                {
                    'name': 'Тест',
                    'phone': '+79001234567',
                    'consent': True,
                },
            ),
            content_type='application/json',
        )
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()['ok'])
        self.assertEqual(ContactMessage.objects.count(), 1)
        msg = ContactMessage.objects.first()
        self.assertIn('консультацию', msg.message.lower())

    def test_consultation_quick_requires_consent(self):
        url = reverse('clinic:consultation_quick')
        r = Client().post(
            url,
            data=json.dumps(
                {
                    'name': 'Тест',
                    'phone': '+79001234567',
                    'consent': False,
                },
            ),
            content_type='application/json',
        )
        self.assertEqual(r.status_code, 400)
        self.assertFalse(r.json()['ok'])
        self.assertIn('consent', r.json()['errors'])

    def test_booking_doctors_filters_by_branch(self):
        b_ther = ServiceBranch.objects.get(slug='therapy')
        b_ortho = ServiceBranch.objects.get(slug='orthodontics')
        svc = Service.objects.create(
            name='Лечение кариеса',
            description='',
            price=2000,
            duration_minutes=30,
            branch=b_ther,
        )
        d_ok = Doctor.objects.create(last_name='Терапевт', first_name='Иван', is_active=True)
        d_ok.branches.add(b_ther)
        d_wrong = Doctor.objects.create(
            last_name='Ортодонт',
            first_name='Пётр',
            is_active=True,
        )
        d_wrong.branches.add(b_ortho)
        d_univ = Doctor.objects.create(last_name='Универсал', first_name='Сидор', is_active=True)
        r = Client().get(reverse('clinic:booking_doctors'), {'service': str(svc.pk)})
        self.assertEqual(r.status_code, 200)
        ids = {d['id'] for d in r.json()['doctors']}
        self.assertIn(d_ok.pk, ids)
        self.assertIn(d_univ.pk, ids)
        self.assertNotIn(d_wrong.pk, ids)

    def test_booking_doctors_no_branch_lists_all_active(self):
        svc = Service.objects.create(
            name='Общая',
            description='',
            price=1000,
            duration_minutes=20,
            branch=None,
        )
        Doctor.objects.create(last_name='А', first_name='Б', is_active=True)
        r = Client().get(reverse('clinic:booking_doctors'), {'service': str(svc.pk)})
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(len(r.json()['doctors']), 1)

    def test_doctor_list_filters_by_branch(self):
        b_ther = ServiceBranch.objects.get(slug='therapy')
        b_ortho = ServiceBranch.objects.get(slug='orthodontics')
        d_ok = Doctor.objects.create(last_name='Терапевт', first_name='Иван', is_active=True)
        d_ok.branches.add(b_ther)
        d_wrong = Doctor.objects.create(
            last_name='Ортодонт',
            first_name='Пётр',
            is_active=True,
        )
        d_wrong.branches.add(b_ortho)
        url = reverse('clinic:doctor_list')
        r = Client().get(url, {'branch': str(b_ther.pk)})
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        self.assertIn('doctor-' + str(d_ok.pk), body)
        self.assertNotIn('doctor-' + str(d_wrong.pk), body)

    def test_service_list_filters_by_branch(self):
        b_ther = ServiceBranch.objects.get(slug='therapy')
        b_ortho = ServiceBranch.objects.get(slug='orthodontics')
        s_ok = Service.objects.create(
            name='Лечение кариеса',
            description='',
            price=2000,
            duration_minutes=30,
            branch=b_ther,
        )
        s_wrong = Service.objects.create(
            name='Брекеты',
            description='',
            price=50000,
            duration_minutes=60,
            branch=b_ortho,
        )
        url = reverse('clinic:service_list')
        r = Client().get(url, {'branch': str(b_ther.pk)})
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        self.assertIn('id="service-' + str(s_ok.pk) + '"', body)
        self.assertNotIn('id="service-' + str(s_wrong.pk) + '"', body)

    def test_doctor_list_search_casefold_lowercase_query(self):
        Doctor.objects.create(
            last_name='Петров',
            first_name='Алексей',
            specialization='Терапевт',
            is_active=True,
        )
        url = reverse('clinic:doctor_list')
        r = Client().get(url, {'q': 'петр'})
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        doctors = Doctor.objects.filter(last_name='Петров')
        self.assertEqual(doctors.count(), 1)
        self.assertIn('id="doctor-' + str(doctors.first().pk) + '"', body)

    def test_service_list_search_casefold_lowercase_query(self):
        svc = Service.objects.create(
            name='Профессиональная чистка',
            description='AirFlow',
            price=4000,
            duration_minutes=60,
        )
        url = reverse('clinic:service_list')
        r = Client().get(url, {'q': 'профессиональная'})
        self.assertEqual(r.status_code, 200)
        body = r.content.decode()
        self.assertIn('id="service-' + str(svc.pk) + '"', body)

    def test_build_service_groups_by_branch_and_unassigned(self):
        b_ther = ServiceBranch.objects.get(slug='therapy')
        s_branch = Service.objects.create(
            name='Навигация терапия',
            description='',
            price=100,
            duration_minutes=15,
            branch=b_ther,
        )
        s_loose = Service.objects.create(
            name='Навигация общая',
            description='',
            price=200,
            duration_minutes=20,
            branch=None,
        )
        rows = list(
            Service.objects.filter(pk__in=[s_branch.pk, s_loose.pk]).order_by('name'),
        )
        branches = ServiceBranch.objects.filter(is_active=True).order_by(
            'sort_order',
            'name',
        )
        groups = build_service_groups(rows, branches)
        self.assertGreaterEqual(len(groups), 2)
        slugs = [
            g['branch'].slug if g['branch'] else 'other'
            for g in groups
            if s_branch in g['services'] or s_loose in g['services']
        ]
        self.assertIn(b_ther.slug, slugs)
        self.assertIn('other', slugs)
        for g in groups:
            if g['branch'] is None:
                self.assertEqual(g['section_title'], 'Общие услуги')
                self.assertIn(s_loose, g['services'])

    def test_build_service_groups_filter_branch(self):
        b_ther = ServiceBranch.objects.get(slug='therapy')
        s1 = Service.objects.create(
            name='Только фильтр',
            description='',
            price=50,
            duration_minutes=10,
            branch=b_ther,
        )
        rows = [s1]
        branches = ServiceBranch.objects.filter(is_active=True).order_by(
            'sort_order',
            'name',
        )
        groups = build_service_groups(rows, branches, filter_branch=b_ther)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]['branch'], b_ther)
        self.assertEqual(groups[0]['services'], rows)
        self.assertEqual(
            build_service_groups([], branches, filter_branch=b_ther),
            [],
        )

    def test_doctor_detail_ok(self):
        d = Doctor.objects.create(
            last_name='Петров',
            first_name='Пётр',
            specialization='Терапевт',
            is_active=True,
        )
        r = self.client.get(reverse('clinic:doctor_detail', kwargs={'slug': d.slug}))
        self.assertEqual(r.status_code, 200)
        self.assertIn('Петров', r.content.decode())

    def test_doctor_detail_redirect_from_pk(self):
        d = Doctor.objects.create(
            last_name='Редирект',
            first_name='Тест',
            is_active=True,
        )
        legacy = reverse('clinic:doctor_detail_legacy', kwargs={'pk': d.pk})
        r = self.client.get(legacy)
        self.assertEqual(r.status_code, 301)
        self.assertEqual(
            r.headers['Location'],
            reverse('clinic:doctor_detail', kwargs={'slug': d.slug}),
        )

    def test_doctor_detail_bad_slug_404(self):
        r = self.client.get(reverse('clinic:doctor_detail', kwargs={'slug': 'no-such-slug'}))
        self.assertEqual(r.status_code, 404)

    def test_doctor_detail_inactive_404(self):
        d = Doctor.objects.create(
            last_name='Скрытый',
            first_name='Иван',
            is_active=False,
        )
        r = self.client.get(reverse('clinic:doctor_detail', kwargs={'slug': d.slug}))
        self.assertEqual(r.status_code, 404)

    def test_privacy_page_ok(self):
        r = self.client.get(reverse('clinic:privacy'))
        self.assertEqual(r.status_code, 200)
        body = r.content.decode().lower()
        self.assertIn('персональн', body)

    def test_contact_post_creates_message(self):
        url = reverse('clinic:contact')
        before = ContactMessage.objects.count()
        r = self.client.post(
            url,
            {
                'name': 'Диплом Тест',
                'phone': '+79990001122',
                'email': '',
                'message': 'Текст из автотеста',
            },
        )
        self.assertEqual(r.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), before + 1)
        self.assertTrue(ContactMessage.objects.filter(name='Диплом Тест').exists())

    def test_booking_slots_json_returns_slots(self):
        b_ther = ServiceBranch.objects.get(slug='therapy')
        svc = Service.objects.create(
            name='СлотТест',
            description='',
            price=1000,
            duration_minutes=30,
            branch=b_ther,
        )
        doc = Doctor.objects.create(last_name='Слотов', first_name='Врач', is_active=True)
        doc.branches.add(b_ther)
        moscow = ZoneInfo('Europe/Moscow')
        fixed_now = datetime(2026, 6, 8, 11, 0, 0, tzinfo=moscow)
        day = date(2026, 6, 8)
        url = reverse('clinic:booking_slots')
        with patch('django.utils.timezone.now', return_value=fixed_now):
            r = self.client.get(
                url,
                {'doctor': str(doc.pk), 'service': str(svc.pk), 'date': day.isoformat()},
            )
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn('slots', data)
        self.assertGreater(len(data['slots']), 0)

    def test_book_appointment_post_redirects_success(self):
        b_ther = ServiceBranch.objects.get(slug='therapy')
        svc = Service.objects.create(
            name='ЗаписьТест',
            description='',
            price=1500,
            duration_minutes=30,
            branch=b_ther,
        )
        doc = Doctor.objects.create(last_name='Приёмов', first_name='Иван', is_active=True)
        doc.branches.add(b_ther)
        moscow = ZoneInfo('Europe/Moscow')
        fixed_now = datetime(2026, 6, 8, 11, 0, 0, tzinfo=moscow)
        day = date(2026, 6, 8)
        with patch('django.utils.timezone.now', return_value=fixed_now):
            slots = available_slots(doc, svc, day)
            self.assertTrue(slots)
            slot_val = slots[0][0].isoformat()
            r = self.client.post(
                reverse('clinic:book'),
                {
                    'service': str(svc.pk),
                    'doctor': str(doc.pk),
                    'appointment_date': day.isoformat(),
                    'slot_start': slot_val,
                    'patient_name': 'Пациент Автотест',
                    'patient_phone': '+79998887766',
                    'notes': '',
                },
            )
        self.assertRedirects(
            r,
            reverse('clinic:booking_success'),
            fetch_redirect_response=False,
        )
        appt = Appointment.objects.filter(patient_name='Пациент Автотест').first()
        self.assertIsNotNone(appt)
        self.assertEqual(appt.doctor_id, doc.pk)
        self.assertEqual(appt.service_id, svc.pk)
