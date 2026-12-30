import { Controller, Get, Param, Post, Patch, Delete, Body, Query, UseGuards } from '@nestjs/common';
import { BookingsService } from './bookings.service.js';
import { CreateBookingDto } from './dto/create-booking.dto.js';
import { UpdateBookingDto } from './dto/update-booking.dto.js';
import { JwtAuthGuard } from '../auth/jwt-auth.guard.js';
import { RolesGuard } from '../auth/roles.guard.js';
import { Roles } from '../auth/roles.decorator.js';
import type { BookingEntity } from './booking.entity.js';

@Controller('bookings')
export class BookingsController {
  constructor(private readonly bookingsService: BookingsService) {}

  @UseGuards(JwtAuthGuard)
  @Get()
  async findAll(@Query('userId') userId?: string): Promise<BookingEntity[]> {
    return this.bookingsService.findAll(userId);
  }

  // Public single-ticket read so QR codes can open in Chrome without logging in
  @Get(':id')
  async findOne(@Param('id') id: string): Promise<BookingEntity> {
    return this.bookingsService.findOne(id);
  }

  @UseGuards(JwtAuthGuard)
  @Post()
  async create(@Body() dto: CreateBookingDto): Promise<BookingEntity> {
    return this.bookingsService.create(dto);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff')
  @Patch(':id')
  async update(@Param('id') id: string, @Body() dto: UpdateBookingDto): Promise<BookingEntity> {
    return this.bookingsService.update(id, dto);
  }

  @UseGuards(JwtAuthGuard)
  @Patch(':id/cancel')
  async cancel(@Param('id') id: string): Promise<BookingEntity> {
    return this.bookingsService.cancel(id);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff')
  @Delete(':id')
  async remove(@Param('id') id: string): Promise<{ message: string }> {
    return this.bookingsService.remove(id);
  }
}
