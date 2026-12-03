from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Customer, Lead, Shop


class DashboardLoginTests(TestCase):
    def test_login_page_offers_super_dashboard(self):
        response = self.client.get(reverse('login'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Login dashboard')
        self.assertContains(response, 'type="radio" name="dashboard" value="super"')
        self.assertContains(response, 'Super Dashboard')

    def test_signup_page_offers_super_dashboard(self):
        response = self.client.get(reverse('signup'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'value="SUPER"',
        )
        self.assertContains(response, 'Super Dashboard (Super Administrator)')

    def test_super_dashboard_signup_creates_superuser(self):
        response = self.client.post(
            reverse('signup'),
            {
                'username': 'super_admin',
                'email': 'super@example.com',
                'dashboard': 'SUPER',
                'password1': 'StrongPass!234',
                'password2': 'StrongPass!234',
            },
        )

        self.assertRedirects(response, reverse('shop_register'))
        user = User.objects.get(username='super_admin')
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_failed_login_preserves_selected_dashboard(self):
        response = self.client.post(
            reverse('login'),
            {
                'username': 'unknown',
                'password': 'wrong-password',
                'dashboard': 'super',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['selected_dashboard'], 'super')
        self.assertContains(response, 'value="super" checked')

    def test_superuser_login_with_super_dashboard_redirects_to_superuser_dashboard(self):
        User.objects.create_superuser(
            username='real_super',
            email='super@example.com',
            password='StrongPass!234',
        )

        response = self.client.post(
            reverse('login'),
            {
                'username': 'real_super',
                'password': 'StrongPass!234',
                'dashboard': 'super',
            },
        )

        self.assertRedirects(response, reverse('superuser_dashboard'))

    def test_non_superuser_login_with_super_dashboard_fails(self):
        User.objects.create_user(
            username='regular_user',
            password='StrongPass!234',
        )

        response = self.client.post(
            reverse('login'),
            {
                'username': 'regular_user',
                'password': 'StrongPass!234',
                'dashboard': 'super',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Access denied. You do not have Super Administrator privileges.')
        # Confirm user is not logged in
        self.assertNotIn('_auth_user_id', self.client.session)


class DashboardShopIsolationTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='shop_admin',
            password='StrongPass!234',
            is_staff=True,
            is_superuser=True,
        )
        self.admin_shop = Shop.objects.create(
            owner=self.admin,
            name='Admin Shop',
            shop_type='Retail',
            phone='1111111111',
            address='Admin address',
        )

        other_owner = User.objects.create_user(
            username='other_owner',
            password='StrongPass!234',
        )
        other_shop = Shop.objects.create(
            owner=other_owner,
            name='Other Shop',
            shop_type='Retail',
            phone='2222222222',
            address='Other address',
        )
        Customer.objects.create(
            shop=other_shop,
            name='Other Customer',
            phone='3333333333',
        )
        Lead.objects.create(
            shop=other_shop,
            customer=Customer.objects.get(shop=other_shop),
            status='NEW',
        )

        self.client.force_login(self.admin)

    def test_new_super_dashboard_starts_empty_without_its_own_shop(self):
        self.admin.shop.delete()

        response = self.client.get(reverse('superuser_dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_shops'], 0)
        self.assertEqual(response.context['total_customers'], 0)
        self.assertEqual(response.context['total_leads'], 0)
        self.assertQuerySetEqual(response.context['customers'], [])

    def test_super_dashboard_only_counts_its_associated_shop(self):
        Customer.objects.create(
            shop=self.admin_shop,
            name='Admin Customer',
            phone='4444444444',
        )
        Lead.objects.create(
            shop=self.admin_shop,
            customer=Customer.objects.get(shop=self.admin_shop),
            status='NEW',
        )

        response = self.client.get(reverse('superuser_dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_shops'], 1)
        self.assertEqual(response.context['total_customers'], 1)
        self.assertEqual(response.context['total_leads'], 1)
        self.assertEqual(response.context['new_leads'], 1)
        self.assertEqual(
            list(response.context['customers'].values_list('name', flat=True)),
            ['Admin Customer'],
        )

    def test_lead_dashboard_only_counts_its_associated_shop(self):
        Customer.objects.create(
            shop=self.admin_shop,
            name='Admin Customer',
            phone='4444444444',
        )
        Lead.objects.create(
            shop=self.admin_shop,
            customer=Customer.objects.get(shop=self.admin_shop),
            status='NEW',
        )

        response = self.client.get(reverse('lead_dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_customers'], 1)
        self.assertEqual(response.context['total_leads'], 1)
        self.assertEqual(response.context['new_leads'], 1)

    def test_reports_page_loads_with_shop_scoped_metrics(self):
        Customer.objects.create(
            shop=self.admin_shop,
            name='Report Customer',
            phone='5555555555',
        )

        response = self.client.get(reverse('reports'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'crm/reports.html')
        self.assertEqual(response.context['total_customers'], 1)
        self.assertEqual(response.context['total_leads'], 0)


class CustomerDeletionTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username='customer_owner',
            password='StrongPass!234',
        )
        self.shop = Shop.objects.create(
            owner=self.owner,
            name='Customer Shop',
            shop_type='Retail',
            phone='1111111111',
            address='Shop address',
        )
        self.customer = Customer.objects.create(
            shop=self.shop,
            name='Delete Me',
            phone='3333333333',
        )
        self.lead = Lead.objects.create(
            shop=self.shop,
            customer=self.customer,
            status='NEW',
        )
        self.client.force_login(self.owner)

    def test_post_deletes_customer_and_its_leads(self):
        response = self.client.post(
            reverse('delete_customer', args=[self.customer.id]),
        )

        self.assertRedirects(response, reverse('customers'))
        self.assertFalse(Customer.objects.filter(id=self.customer.id).exists())
        self.assertFalse(Lead.objects.filter(id=self.lead.id).exists())

    def test_customer_table_shows_delete_action(self):
        response = self.client.get(reverse('customers'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('delete_customer', args=[self.customer.id]))
        self.assertContains(response, 'Deleting this customer will also delete their leads')

    def test_get_does_not_delete_customer(self):
        response = self.client.get(
            reverse('delete_customer', args=[self.customer.id]),
        )

        self.assertEqual(response.status_code, 405)
        self.assertTrue(Customer.objects.filter(id=self.customer.id).exists())

    def test_cannot_delete_customer_from_another_shop(self):
        other_owner = User.objects.create_user(
            username='other_customer_owner',
            password='StrongPass!234',
        )
        other_shop = Shop.objects.create(
            owner=other_owner,
            name='Other Shop',
            shop_type='Retail',
            phone='2222222222',
            address='Other address',
        )
        other_customer = Customer.objects.create(
            shop=other_shop,
            name='Other Customer',
            phone='4444444444',
        )

        response = self.client.post(
            reverse('delete_customer', args=[other_customer.id]),
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Customer.objects.filter(id=other_customer.id).exists())
