import { Controller, Get, Param, Post, Patch, Delete, Body, Query } from '@nestjs/common';
import { BookingsService } from './bookings.service.js';
import { CreateBookingDto } from './dto/create-booking.dto.js';
import { UpdateBookingDto } from './dto/update-booking.dto.js';
import type { BookingEntity } from './booking.entity.js';

@Controller('bookings')
export class BookingsController {
  constructor(private readonly bookingsService: BookingsService) {}

  @Get()
  async findAll(@Query('userId') userId?: string): Promise<BookingEntity[]> {
    return this.bookingsService.findAll(userId);
  }

  @Get(':id')
  async findOne(@Param('id') id: string): Promise<BookingEntity> {
    return this.bookingsService.findOne(id);
  }

  @Post()
  async create(@Body() dto: CreateBookingDto): Promise<BookingEntity> {
    return this.bookingsService.create(dto);
  }

  @Patch(':id')
  async update(@Param('id') id: string, @Body() dto: UpdateBookingDto): Promise<BookingEntity> {
    return this.bookingsService.update(id, dto);
  }

  @Patch(':id/cancel')
  async cancel(@Param('id') id: string): Promise<BookingEntity> {
    return this.bookingsService.cancel(id);
  }

  @Delete(':id')
  async remove(@Param('id') id: string): Promise<{ message: string }> {
    return this.bookingsService.remove(id);
  }
}
