import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { BookingsController } from './bookings.controller.js';
import { BookingsService } from './bookings.service.js';
import { BookingEntity } from './booking.entity.js';
import { ScheduleEntity } from '../routes/schedule.entity.js';

@Module({
  imports: [TypeOrmModule.forFeature([BookingEntity, ScheduleEntity])],
  controllers: [BookingsController],
  providers: [BookingsService],
  exports: [BookingsService, TypeOrmModule],
})
export class BookingsModule {}
