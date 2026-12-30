import { BadRequestException, ConflictException, Injectable, NotFoundException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { BookingEntity } from './booking.entity.js';
import { ScheduleEntity } from '../routes/schedule.entity.js';
import type { CreateBookingDto } from './dto/create-booking.dto.js';
import type { UpdateBookingDto } from './dto/update-booking.dto.js';

@Injectable()
export class BookingsService {
  constructor(
    @InjectRepository(BookingEntity)
    private readonly bookingRepository: Repository<BookingEntity>,
    @InjectRepository(ScheduleEntity)
    private readonly scheduleRepository: Repository<ScheduleEntity>,
  ) {}

  async findAll(userId?: string): Promise<BookingEntity[]> {
    if (userId) {
      return this.bookingRepository.find({ where: { userId } });
    }
    return this.bookingRepository.find();
  }

  async findOne(id: string): Promise<BookingEntity> {
    const booking = await this.bookingRepository.findOne({ where: { id } });
    if (!booking) {
      throw new NotFoundException(`Booking with ID ${id} not found`);
    }
    return booking;
  }

  async create(dto: CreateBookingDto): Promise<BookingEntity> {
    const schedule = await this.scheduleRepository.findOne({
      where: { id: dto.scheduleId },
    });
    if (!schedule) {
      throw new NotFoundException(`Schedule with ID ${dto.scheduleId} not found`);
    }
    if (schedule.availableSeats <= 0) {
      throw new BadRequestException('No seats available on this trip.');
    }

    const existingSeatBookings = await this.bookingRepository.find({
      where: { scheduleId: dto.scheduleId, seatNumber: dto.seatNumber },
    });
    const seatTaken = existingSeatBookings.some((b) => b.status !== 'cancelled');
    if (seatTaken) {
      throw new ConflictException(
        `Seat ${dto.seatNumber} is already booked on this trip. Please choose another seat.`,
      );
    }

    schedule.availableSeats = Math.max(0, schedule.availableSeats - 1);
    await this.scheduleRepository.save(schedule);

    const booking = this.bookingRepository.create({
      ...dto,
      status: 'confirmed',
    });
    return this.bookingRepository.save(booking);
  }

  async update(id: string, dto: UpdateBookingDto): Promise<BookingEntity> {
    await this.bookingRepository.update(id, dto);
    return this.findOne(id);
  }

  async cancel(id: string): Promise<BookingEntity> {
    const booking = await this.findOne(id);
    if (booking.status !== 'cancelled') {
      booking.status = 'cancelled';
      const saved = await this.bookingRepository.save(booking);

      const schedule = await this.scheduleRepository.findOne({
        where: { id: booking.scheduleId },
      });
      if (schedule) {
        schedule.availableSeats = Math.min(schedule.totalSeats, schedule.availableSeats + 1);
        await this.scheduleRepository.save(schedule);
      }
      return saved;
    }
    return booking;
  }

  async remove(id: string): Promise<{ message: string }> {
    const booking = await this.bookingRepository.findOne({ where: { id } });
    if (!booking) {
      throw new NotFoundException(`Booking with ID ${id} not found`);
    }
    const result = await this.bookingRepository.delete(id);
    if (!result.affected) {
      throw new NotFoundException(`Booking with ID ${id} not found`);
    }
    if (booking.status !== 'cancelled') {
      const schedule = await this.scheduleRepository.findOne({
        where: { id: booking.scheduleId },
      });
      if (schedule) {
        schedule.availableSeats = Math.min(schedule.totalSeats, schedule.availableSeats + 1);
        await this.scheduleRepository.save(schedule);
      }
    }
    return { message: `Booking ${id} deleted successfully` };
  }
}
