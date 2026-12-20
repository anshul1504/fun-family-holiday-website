from django.test import TestCase
from .models import Tour, Enquiry

class WebsiteTests(TestCase):
    fixtures = ['tours.json']

    def test_catalog(self):
        self.assertEqual(Tour.objects.count(),29)
        for tour in Tour.objects.all():
            self.assertContains(self.client.get('/tours/'+tour.slug+'/'),tour.name.split(' ')[0])
        self.assertEqual(len(self.client.get('/tours/?q=bali').context['tours']),1)

    def test_request(self):
        url='/tours/serene-bali/'
        data={'name':'Test','phone':'123','travellers':3}
        self.client.post(url,data)
        self.assertFalse(Enquiry.objects.exists())
        data['phone']='9999999999'
        self.assertContains(self.client.post(url,data,follow=True),'enquiry has been saved')
        self.assertEqual(Enquiry.objects.get().tour.slug,'serene-bali')

    def test_itineraries(self):
        from django.contrib.staticfiles import finders
        for tour in Tour.objects.all():
            self.assertTrue(finders.find(tour.destination['photo']))
            self.assertEqual(len(tour.destination['days']),tour.nights+1)
            self.assertTrue(tour.destination['hotels'])
            response=self.client.get('/tours/'+tour.slug+'/')
            self.assertContains(response,'class="day"',count=tour.nights+1)
            self.assertEqual(sum(s['nights'] for s in response.context['stops']),tour.nights)

    def test_filters(self):
        for length in ('short', 'medium','long'):
            results=self.client.get('/tours/',{'duration':length,'category':'International'}).context['tours']
            self.assertTrue(results)
            for tour in results:
                self.assertEqual(tour.category,'International')
                self.assertEqual(length,'short' if tour.nights<=4 else 'long' if tour.nights>=7 else 'medium')

    def test_home_quote(self):
        data=dict(destination='Kashmir',name='Test',phone='9999999999',travellers=4,length='medium',budget='1 to 2 lakh',origin='Indore')
        self.assertContains(self.client.post('/',data,follow=True),'Your enquiry is saved')
        quote=Enquiry.objects.get()
        for value in ['Indore','Kashmir','5-6 nights','1 to 2 lakh']:
            self.assertIn(value,quote.message)

    def test_hotel(self):
        data=dict(hotel='Custom Hotel',city='Goa',name='Test',phone='9999999999',travellers=4,departure='2035-02-02',checkout='2035-02-01')
        self.assertContains(self.client.post('/hotels/',data),'Check-out must be after check-in')
        self.assertFalse(Enquiry.objects.exists())
        data['checkout']='2035-02-04'
        self.assertContains(self.client.post('/hotels/',data,follow=True),'Custom Hotel has been saved')
        self.assertEqual(Enquiry.objects.get().hotel,'Custom Hotel')

    def test_hotel_pages(self):
        from .views import get_stays
        STAYS = get_stays()
        from django.contrib.staticfiles import finders
        self.assertEqual(len(STAYS),18)
        for stay in STAYS:
            response=self.client.get('/hotels/'+stay['slug']+'/')
            self.assertEqual(response.status_code,200)
            self.assertEqual(response.context['form']['hotel'].value(),stay['name'])
            for photo in stay['photos']:
                self.assertTrue(finders.find('hotels/'+photo['file']+'.webp'))
        self.assertEqual(self.client.get('/hotels/missing/').status_code,404)

    def test_navigation(self):
        home=self.client.get('/')
        self.assertNotContains(home,'class="crumbs wrap"')
        self.assertNotContains(home,'id="pause"')
        for url in ['/gallery/','/hotels/','/payment-policy/','/about/','/faq/','/credits/','/tours/','/plan/']:
            self.assertContains(self.client.get(url),'class="crumbs wrap"')

    def test_package_content(self):
        from django.contrib.staticfiles import finders
        for tour in Tour.objects.all():
            place=tour.destination
            self.assertGreaterEqual(len({p['photo'] for p in place['gallery']}),3)
            for photo in place['gallery']:
                self.assertTrue(finders.find(photo['photo']))
            for day in place['days']:
                self.assertGreater(len(day['paragraph']),60)
                for event in day['events']:
                    self.assertTrue(finders.find(event['photo']))
                    self.assertTrue(event['title'])
            html=self.client.get('/tours/'+tour.slug+'/').content.decode().lower()
            self.assertNotIn('makemytrip',html)
            self.assertNotIn('sample hotels',html)
            self.assertIn('3-star &amp; 4-star hotels',html)
