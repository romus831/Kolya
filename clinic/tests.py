import json

from django.test import Client, TestCase
from django.urls import reverse

from clinic.models import ContactMessage, Doctor, Service, ServiceBranch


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
