import 'reflect-metadata';
import { NestFactory } from '@nestjs/core';
import { DataSource } from 'typeorm';
import * as bcrypt from 'bcrypt';
import { AppModule } from './app.module.js';
import { CompanyEntity } from './companies/company.entity.js';
import { UserEntity, type UserRole } from './users/user.entity.js';
import { BusEntity } from './buses/bus.entity.js';
import { RouteEntity } from './routes/route.entity.js';
import { ScheduleEntity } from './routes/schedule.entity.js';
import { BookingEntity } from './bookings/booking.entity.js';
import { PaymentEntity } from './payments/payment.entity.js';
import { ReportEntity } from './reports/report.entity.js';
import { DriverApplicationEntity } from './driver-applications/driver-application.entity.js';
import { SupportTicketEntity } from './support/support-ticket.entity.js';
import { TripNotificationEntity } from './notifications/trip-notification.entity.js';

function formatIsoDate(offsetDays = 0): string {
  const date = new Date();
  date.setUTCDate(date.getUTCDate() + offsetDays);
  return date.toISOString().slice(0, 10);
}

async function seed() {
  const app = await NestFactory.createApplicationContext(AppModule, {
    logger: ['error', 'warn'],
  });

  try {
    const dataSource = app.get(DataSource);

    const companyRepo = dataSource.getRepository(CompanyEntity);
    const userRepo = dataSource.getRepository(UserEntity);
    const busRepo = dataSource.getRepository(BusEntity);
    const routeRepo = dataSource.getRepository(RouteEntity);
    const scheduleRepo = dataSource.getRepository(ScheduleEntity);
    const bookingRepo = dataSource.getRepository(BookingEntity);
    const paymentRepo = dataSource.getRepository(PaymentEntity);
    const reportRepo = dataSource.getRepository(ReportEntity);
    const driverAppRepo = dataSource.getRepository(DriverApplicationEntity);
    const ticketRepo = dataSource.getRepository(SupportTicketEntity);
    const notificationRepo = dataSource.getRepository(TripNotificationEntity);

    // 1. Companies
    const companySeeds: Array<Partial<CompanyEntity> & { name: string }> = [
      {
        name: 'TegaBus Express',
        code: 'TBX',
        contactEmail: 'admin@tegabus.com',
        contactPhone: '+250 788 000 001',
        status: 'Active',
      },
      {
        name: 'Kivu Belt',
        code: 'KVB',
        contactEmail: 'admin@kivubelt.rw',
        contactPhone: '+250 788 500 800',
        status: 'Active',
      },
      {
        name: 'Volcano Express',
        code: 'VLC',
        contactEmail: 'ops@volcanoexpress.rw',
        contactPhone: '+250 788 300 400',
        status: 'Active',
      },
    ];

    const companiesByCode = new Map<string, CompanyEntity>();
    for (const item of companySeeds) {
      let company = await companyRepo.findOne({ where: { name: item.name } });
      if (!company) {
        company = await companyRepo.save(companyRepo.create(item));
      }
      if (company.code) {
        companiesByCode.set(company.code, company);
      }
    }

    const tegaBus = companiesByCode.get('TBX')!;
    const kivuBelt = companiesByCode.get('KVB')!;
    const volcano = companiesByCode.get('VLC')!;

    // 2. Users (includes admin@tegabus.com / TegaBus@2026!)
    const userSeeds: Array<{
      email: string;
      name: string;
      password: string;
      role: UserRole;
      phone: string;
      city: string;
      companyId?: string;
      status: 'active' | 'suspended';
    }> = [
      {
        email: 'admin@tegabus.com',
        name: 'TegaBus Admin',
        password: 'TegaBus@2026!',
        role: 'super_admin',
        phone: '+250 788 000 001',
        city: 'Kigali',
        companyId: tegaBus.id,
        status: 'active',
      },
      {
        email: 'admin@kivubelt.rw',
        name: 'Grace Mukamana',
        password: 'KivuBelt@2026!',
        role: 'admin',
        phone: '+250 788 500 800',
        city: 'Rubavu',
        companyId: kivuBelt.id,
        status: 'active',
      },
      {
        email: 'staff@tegabus.com',
        name: 'Claude Niyonzima',
        password: 'Staff@2026!',
        role: 'staff',
        phone: '+250 788 210 340',
        city: 'Kigali',
        companyId: tegaBus.id,
        status: 'active',
      },
      {
        email: 'jean.bosco@tegabus.com',
        name: 'Jean Bosco',
        password: 'Driver@2026!',
        role: 'driver',
        phone: '+250 788 112 233',
        city: 'Kigali',
        companyId: tegaBus.id,
        status: 'active',
      },
      {
        email: 'eric.habimana@kivubelt.rw',
        name: 'Eric Habimana',
        password: 'Driver@2026!',
        role: 'driver',
        phone: '+250 788 445 566',
        city: 'Muhanga',
        companyId: kivuBelt.id,
        status: 'active',
      },
      {
        email: 'alice.uwimana@gmail.com',
        name: 'Alice Uwimana',
        password: 'Rider@2026!',
        role: 'passenger',
        phone: '+250 788 123 456',
        city: 'Kigali',
        status: 'active',
      },
    ];

    const usersByEmail = new Map<string, UserEntity>();
    for (const item of userSeeds) {
      let user = await userRepo.findOne({ where: { email: item.email } });
      if (!user) {
        const passwordHash = await bcrypt.hash(item.password, 10);
        user = await userRepo.save(
          userRepo.create({
            email: item.email,
            name: item.name,
            phone: item.phone,
            city: item.city,
            companyId: item.companyId,
            passwordHash,
            role: item.role,
            status: item.status,
          }),
        );
      } else if (item.email === 'admin@tegabus.com') {
        user.passwordHash = await bcrypt.hash(item.password, 10);
        user.role = 'super_admin';
        user.status = 'active';
        user = await userRepo.save(user);
      }
      usersByEmail.set(user.email, user);
    }

    const adminUser = usersByEmail.get('admin@tegabus.com')!;
    const driver1 = usersByEmail.get('jean.bosco@tegabus.com')!;
    const driver2 = usersByEmail.get('eric.habimana@kivubelt.rw')!;
    const rider = usersByEmail.get('alice.uwimana@gmail.com')!;

    // 3. Buses
    const busSeeds: Array<Partial<BusEntity> & { plateNumber: string }> = [
      {
        plateNumber: 'RAD 100A',
        model: 'Kivu Belt Coach',
        capacity: 45,
        companyId: kivuBelt.id,
        status: 'active',
        batteryLevel: 91,
        latitude: -1.9441,
        longitude: 30.0619,
        speed: 62,
      },
      {
        plateNumber: 'RAB 220B',
        model: 'Volcano Express',
        capacity: 40,
        companyId: volcano.id,
        status: 'active',
        batteryLevel: 84,
        latitude: -2.078,
        longitude: 29.7567,
        speed: 54,
      },
      {
        plateNumber: 'RAC 330C',
        model: 'TegaBus Hybrid',
        capacity: 50,
        companyId: tegaBus.id,
        status: 'active',
        batteryLevel: 79,
        latitude: -2.5967,
        longitude: 29.7394,
        speed: 0,
      },
      {
        plateNumber: 'RAD 505F',
        model: 'BYD Electric Bus',
        capacity: 30,
        companyId: tegaBus.id,
        status: 'active',
        batteryLevel: 95,
        latitude: -1.9536,
        longitude: 30.0927,
        speed: 48,
      },
      {
        plateNumber: 'RAD 202B',
        model: 'KingLong EV',
        capacity: 28,
        companyId: tegaBus.id,
        status: 'maintenance',
        batteryLevel: 42,
        latitude: -1.9706,
        longitude: 30.1044,
        speed: 0,
      },
    ];

    const busesByPlate = new Map<string, BusEntity>();
    for (const item of busSeeds) {
      let bus = await busRepo.findOne({ where: { plateNumber: item.plateNumber } });
      if (!bus) {
        bus = await busRepo.save(busRepo.create(item));
      }
      busesByPlate.set(bus.plateNumber, bus);
    }

    // 4. Routes
    const routeSeeds: Array<Partial<RouteEntity> & { origin: string; destination: string }> = [
      {
        origin: 'Kigali',
        destination: 'Rubavu',
        distanceKm: 155,
        estimatedMinutes: 210,
        fareAmount: 3500,
        companyId: kivuBelt.id,
      },
      {
        origin: 'Muhanga',
        destination: 'Ngororero',
        distanceKm: 52,
        estimatedMinutes: 90,
        fareAmount: 1500,
        companyId: tegaBus.id,
      },
      {
        origin: 'Kigali',
        destination: 'Huye',
        distanceKm: 130,
        estimatedMinutes: 180,
        fareAmount: 3000,
        companyId: tegaBus.id,
      },
      {
        origin: 'Kigali',
        destination: 'Musanze',
        distanceKm: 95,
        estimatedMinutes: 130,
        fareAmount: 2000,
        companyId: volcano.id,
      },
      {
        origin: 'Kigali',
        destination: 'Rusizi',
        distanceKm: 225,
        estimatedMinutes: 300,
        fareAmount: 5500,
        companyId: kivuBelt.id,
      },
    ];

    const routesByKey = new Map<string, RouteEntity>();
    for (const item of routeSeeds) {
      let route = await routeRepo.findOne({
        where: { origin: item.origin, destination: item.destination },
      });
      if (!route) {
        route = await routeRepo.save(routeRepo.create(item));
      }
      routesByKey.set(`${route.origin}->${route.destination}`, route);
    }

    const today = formatIsoDate(0);
    const tomorrow = formatIsoDate(1);
    const yesterday = formatIsoDate(-1);

    // 5. Schedules
    const scheduleSeeds: Array<{
      key: string;
      routeKey: string;
      busPlate: string;
      driverId: string;
      departureDate: string;
      departureTime: string;
      timing: 'Right Now' | 'Today' | 'Upcoming';
      status: 'Published' | 'In progress' | 'Completed';
      availableSeats: number;
      totalSeats: number;
    }> = [
      {
        key: 'kgl-rbv-now',
        routeKey: 'Kigali->Rubavu',
        busPlate: 'RAD 100A',
        driverId: driver1.id,
        departureDate: today,
        departureTime: '08:00:00',
        timing: 'Right Now',
        status: 'In progress',
        availableSeats: 17,
        totalSeats: 45,
      },
      {
        key: 'mhg-ngr-today',
        routeKey: 'Muhanga->Ngororero',
        busPlate: 'RAB 220B',
        driverId: driver2.id,
        departureDate: today,
        departureTime: '14:00:00',
        timing: 'Today',
        status: 'Published',
        availableSeats: 24,
        totalSeats: 40,
      },
      {
        key: 'kgl-hye-up',
        routeKey: 'Kigali->Huye',
        busPlate: 'RAC 330C',
        driverId: driver1.id,
        departureDate: tomorrow,
        departureTime: '09:30:00',
        timing: 'Upcoming',
        status: 'Published',
        availableSeats: 28,
        totalSeats: 50,
      },
      {
        key: 'kgl-msz-done',
        routeKey: 'Kigali->Musanze',
        busPlate: 'RAD 505F',
        driverId: driver2.id,
        departureDate: yesterday,
        departureTime: '06:30:00',
        timing: 'Today',
        status: 'Completed',
        availableSeats: 0,
        totalSeats: 30,
      },
    ];

    const schedulesByKey = new Map<string, ScheduleEntity>();
    for (const item of scheduleSeeds) {
      const route = routesByKey.get(item.routeKey)!;
      const bus = busesByPlate.get(item.busPlate)!;
      let schedule = await scheduleRepo.findOne({
        where: {
          routeId: route.id,
          busNumber: bus.plateNumber,
          departureTime: item.departureTime,
        },
      });
      if (!schedule) {
        schedule = await scheduleRepo.save(
          scheduleRepo.create({
            routeId: route.id,
            busId: bus.id,
            driverId: item.driverId,
            busNumber: bus.plateNumber,
            departureDate: item.departureDate,
            departureTime: item.departureTime,
            timing: item.timing,
            status: item.status,
            availableSeats: item.availableSeats,
            totalSeats: item.totalSeats,
          }),
        );
      }
      schedulesByKey.set(item.key, schedule);
    }

    const schedLive = schedulesByKey.get('kgl-rbv-now')!;
    const schedToday = schedulesByKey.get('mhg-ngr-today')!;
    const schedDone = schedulesByKey.get('kgl-msz-done')!;

    // 6. Bookings
    const bookingSeeds: Array<Partial<BookingEntity> & { bookingRef: string }> = [
      {
        bookingRef: 'GNB-2026-0001',
        userId: rider.id,
        scheduleId: schedLive.id,
        seatNumber: 4,
        seatLabel: 'A04',
        qrToken: 'QR-GNB-2026-0001',
        status: 'confirmed',
        amountPaid: 3500,
        paymentMethod: 'momo',
      },
      {
        bookingRef: 'GNB-2026-0002',
        userId: rider.id,
        scheduleId: schedToday.id,
        seatNumber: 12,
        seatLabel: 'B02',
        qrToken: 'QR-GNB-2026-0002',
        status: 'pending',
        amountPaid: 1500,
        paymentMethod: 'airtel',
      },
      {
        bookingRef: 'GNB-2026-0003',
        userId: rider.id,
        scheduleId: schedDone.id,
        seatNumber: 7,
        seatLabel: 'A07',
        qrToken: 'QR-GNB-2026-0003',
        status: 'completed',
        amountPaid: 2000,
        paymentMethod: 'card',
      },
    ];

    const bookingsByRef = new Map<string, BookingEntity>();
    for (const item of bookingSeeds) {
      let booking = await bookingRepo.findOne({ where: { bookingRef: item.bookingRef } });
      if (!booking) {
        booking = await bookingRepo.save(bookingRepo.create(item));
      }
      bookingsByRef.set(item.bookingRef, booking);
    }

    // 7. Payments
    const paymentSeeds: Array<Partial<PaymentEntity> & { transactionRef: string }> = [
      {
        transactionRef: 'TXN-MOMO-2026-0001',
        bookingId: bookingsByRef.get('GNB-2026-0001')!.id,
        userId: rider.id,
        method: 'momo',
        amount: 3500,
        currency: 'RWF',
        status: 'paid',
      },
      {
        transactionRef: 'TXN-AIRTEL-2026-0002',
        bookingId: bookingsByRef.get('GNB-2026-0002')!.id,
        userId: rider.id,
        method: 'airtel',
        amount: 1500,
        currency: 'RWF',
        status: 'pending',
      },
      {
        transactionRef: 'TXN-CARD-2026-0003',
        bookingId: bookingsByRef.get('GNB-2026-0003')!.id,
        userId: rider.id,
        method: 'card',
        amount: 2000,
        currency: 'RWF',
        status: 'paid',
      },
    ];

    for (const item of paymentSeeds) {
      const existing = await paymentRepo.findOne({ where: { transactionRef: item.transactionRef } });
      if (!existing) {
        await paymentRepo.save(paymentRepo.create(item));
      }
    }

    // 8. Reports
    const reportSeeds: Array<Partial<ReportEntity> & { title: string }> = [
      {
        title: 'Monthly Revenue Summary',
        type: 'financial',
        generatedBy: adminUser.email,
        summary: 'Consolidated MoMo, Airtel Money, and card ticket settlements across active corridors.',
      },
      {
        title: 'Route Punctuality Report',
        type: 'operational',
        generatedBy: adminUser.email,
        summary: 'On-time departure and arrival performance for Kigali–Rubavu, Kigali–Huye, and Muhanga–Ngororero.',
      },
      {
        title: 'Fleet Readiness & Battery Health',
        type: 'fleet',
        generatedBy: adminUser.email,
        summary: '4 active coaches ready for dispatch; 1 electric bus (RAD 202B) scheduled for maintenance.',
      },
    ];

    for (const item of reportSeeds) {
      const existing = await reportRepo.findOne({ where: { title: item.title } });
      if (!existing) {
        await reportRepo.save(reportRepo.create(item));
      }
    }

    // 9. Driver Applications
    const driverAppSeeds: Array<Partial<DriverApplicationEntity> & { email: string }> = [
      {
        fullName: 'Patrick Mugisha',
        email: 'patrick.mugisha@tegabus.com',
        phone: '+250 788 778 899',
        licenceNumber: 'RW-PSV-2026-4410',
        licenceCategory: 'D1',
        companyId: tegaBus.id,
        requestedPlate: 'RAD 505F',
        status: 'Pending',
      },
      {
        fullName: 'Emmanuel Ndayisaba',
        email: 'emmanuel.n@kivubelt.rw',
        phone: '+250 788 334 455',
        licenceNumber: 'RW-PSV-2025-1982',
        licenceCategory: 'D',
        companyId: kivuBelt.id,
        requestedPlate: 'RAD 100A',
        status: 'Approved',
      },
    ];

    for (const item of driverAppSeeds) {
      const existing = await driverAppRepo.findOne({ where: { email: item.email } });
      if (!existing) {
        await driverAppRepo.save(driverAppRepo.create(item));
      }
    }

    // 10. Support Tickets
    const ticketSeeds: Array<Partial<SupportTicketEntity> & { ticketCode: string }> = [
      {
        ticketCode: 'SUP-2026-0001',
        userId: rider.id,
        companyId: tegaBus.id,
        category: 'Booking & Payment',
        message: 'Requested confirmation receipt for Mobile Money payment on booking GNB-2026-0001.',
        owner: 'Company Admin',
        status: 'Pending',
      },
      {
        ticketCode: 'SUP-2026-0002',
        userId: rider.id,
        companyId: volcano.id,
        category: 'Trip Schedule',
        message: 'Asked about earlier morning departure options for Kigali to Musanze.',
        owner: 'Platform Support',
        status: 'Resolved',
      },
    ];

    for (const item of ticketSeeds) {
      const existing = await ticketRepo.findOne({ where: { ticketCode: item.ticketCode } });
      if (!existing) {
        await ticketRepo.save(ticketRepo.create(item));
      }
    }

    // 11. Trip Notifications
    const notificationSeeds: Array<Partial<TripNotificationEntity> & { message: string }> = [
      {
        scheduleId: schedLive.id,
        companyId: kivuBelt.id,
        driverId: driver1.id,
        type: 'DEPARTURE',
        routeLabel: 'Kigali → Rubavu',
        message: 'Bus RAD 100A departed Nyabugogo terminal on schedule.',
        updatedEta: '11:30',
        isRead: false,
      },
      {
        scheduleId: schedToday.id,
        companyId: tegaBus.id,
        driverId: driver2.id,
        type: 'BOARDING',
        routeLabel: 'Muhanga → Ngororero',
        message: 'Boarding opens 20 minutes before the 14:00 departure.',
        updatedEta: '15:30',
        isRead: false,
      },
      {
        scheduleId: schedDone.id,
        companyId: volcano.id,
        driverId: driver2.id,
        type: 'ARRIVAL',
        routeLabel: 'Kigali → Musanze',
        message: 'Trip completed safely at Musanze Main Park.',
        updatedEta: '08:40',
        isRead: true,
      },
    ];

    for (const item of notificationSeeds) {
      const existing = await notificationRepo.findOne({ where: { message: item.message } });
      if (!existing) {
        await notificationRepo.save(notificationRepo.create(item));
      }
    }

    console.log('✅ Seed complete across all 11 tables:');
    console.log(`   - companies:           ${await companyRepo.count()}`);
    console.log(`   - users:               ${await userRepo.count()} (admin: admin@tegabus.com / TegaBus@2026!)`);
    console.log(`   - buses:               ${await busRepo.count()}`);
    console.log(`   - routes:              ${await routeRepo.count()}`);
    console.log(`   - schedules:           ${await scheduleRepo.count()}`);
    console.log(`   - bookings:            ${await bookingRepo.count()}`);
    console.log(`   - payments:            ${await paymentRepo.count()}`);
    console.log(`   - reports:             ${await reportRepo.count()}`);
    console.log(`   - driver_applications: ${await driverAppRepo.count()}`);
    console.log(`   - support_tickets:     ${await ticketRepo.count()}`);
    console.log(`   - trip_notifications:  ${await notificationRepo.count()}`);
  } finally {
    await app.close();
  }
}

seed().catch((error) => {
  console.error('❌ Seed failed:', error);
  process.exit(1);
});
