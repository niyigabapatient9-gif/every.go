import { Module } from '@nestjs/common';
import { ConfigModule, ConfigService } from '@nestjs/config';
import { CacheModule } from '@nestjs/cache-manager';
import { ThrottlerModule, ThrottlerGuard } from '@nestjs/throttler';
import { APP_GUARD } from '@nestjs/core';
import { TypeOrmModule } from '@nestjs/typeorm';
import { createObserveModule } from '@nestjs/observe';
import { AppController } from './app.controller.js';
import { AppService } from './app.service.js';
import { UsersModule } from './users/users.module.js';
import { AuthModule } from './auth/auth.module.js';
import { RoutesModule } from './routes/routes.module.js';
import { BusesModule } from './buses/buses.module.js';
import { BookingsModule } from './bookings/bookings.module.js';
import { ReportsModule } from './reports/reports.module.js';
import { UserEntity } from './users/user.entity.js';
import { RouteEntity } from './routes/route.entity.js';
import { ScheduleEntity } from './routes/schedule.entity.js';
import { BusEntity } from './buses/bus.entity.js';
import { BookingEntity } from './bookings/booking.entity.js';
import { ReportEntity } from './reports/report.entity.js';
import { CompanyEntity } from './companies/company.entity.js';
import { DriverApplicationEntity } from './driver-applications/driver-application.entity.js';
import { SupportTicketEntity } from './support/support-ticket.entity.js';
import { TripNotificationEntity } from './notifications/trip-notification.entity.js';
import { PaymentEntity } from './payments/payment.entity.js';

export const { ObserveModule, ObserveInstrument } = createObserveModule();

@Module({
  imports: [
    ConfigModule.forRoot({
      isGlobal: true,
      envFilePath: '.env',
    }),
    CacheModule.register({
      isGlobal: true,
      ttl: 5000,
      max: 100,
    }),
    ThrottlerModule.forRoot([
      {
        ttl: 60000,
        limit: 30,
      },
    ]),
    TypeOrmModule.forRootAsync({
      imports: [ConfigModule],
      inject: [ConfigService],
      useFactory: (configService: ConfigService) => ({
        type: 'mysql',
        host: configService.get<string>('DB_HOST', 'localhost'),
        port: configService.get<number>('DB_PORT', 3306),
        username: configService.get<string>('DB_USER', 'root'),
        password: configService.get<string>('DB_PASSWORD', 'rootpassword'),
        database: configService.get<string>('DB_NAME', 'every_go_db'),
        entities: [
          UserEntity,
          RouteEntity,
          ScheduleEntity,
          BusEntity,
          BookingEntity,
          ReportEntity,
          CompanyEntity,
          DriverApplicationEntity,
          SupportTicketEntity,
          TripNotificationEntity,
          PaymentEntity,
        ],
        synchronize: true,
      }),
    }),
    ObserveModule.forRoot({
      appKey: process.env.OBSERVE_APP_KEY ?? 'YOUR_APP_KEY',
      appSecret: process.env.OBSERVE_APP_SECRET ?? 'YOUR_APP_SECRET',
      serviceId: 'backend',
    }),
    UsersModule,
    AuthModule,
    RoutesModule,
    BusesModule,
    BookingsModule,
    ReportsModule,
  ],
  controllers: [AppController],
  providers: [
    AppService,
    {
      provide: APP_GUARD,
      useClass: ThrottlerGuard,
    },
  ],
})
export class AppModule {}
