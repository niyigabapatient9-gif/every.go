import { Injectable, NotFoundException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { BookingEntity } from './booking.entity.js';
import type { CreateBookingDto } from './dto/create-booking.dto.js';
import type { UpdateBookingDto } from './dto/update-booking.dto.js';

@Injectable()
export class BookingsService {
  constructor(
    @InjectRepository(BookingEntity)
    private readonly bookingRepository: Repository<BookingEntity>,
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
    booking.status = 'cancelled';
    return this.bookingRepository.save(booking);
  }

  async remove(id: string): Promise<{ message: string }> {
    const result = await this.bookingRepository.delete(id);
    if (!result.affected) {
      throw new NotFoundException(`Booking with ID ${id} not found`);
    }
    return { message: `Booking ${id} deleted successfully` };
  }
}
