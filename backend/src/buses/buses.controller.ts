import { Controller, Get, Param, Post, Patch, Delete, Body, UseGuards } from '@nestjs/common';
import { BusesService } from './buses.service.js';
import { CreateBusDto } from './dto/create-bus.dto.js';
import { UpdateBusDto } from './dto/update-bus.dto.js';
import { JwtAuthGuard } from '../auth/jwt-auth.guard.js';
import { RolesGuard } from '../auth/roles.guard.js';
import { Roles } from '../auth/roles.decorator.js';
import type { BusEntity } from './bus.entity.js';

@Controller('buses')
export class BusesController {
  constructor(private readonly busesService: BusesService) {}

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff', 'driver')
  @Get()
  async findAll(): Promise<BusEntity[]> {
    return this.busesService.findAll();
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff', 'driver')
  @Get(':id')
  async findOne(@Param('id') id: string): Promise<BusEntity> {
    return this.busesService.findOne(id);
  }

  // Public live location read for active trip tracking
  @Get(':id/location')
  async getLocation(@Param('id') id: string): Promise<{ latitude?: number; longitude?: number; speed?: number }> {
    return this.busesService.getLocation(id);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff', 'driver')
  @Post(':id/location')
  async updateLocation(
    @Param('id') id: string,
    @Body() body: { latitude: number; longitude: number; speed: number },
  ): Promise<BusEntity> {
    return this.busesService.updateLocation(id, body.latitude, body.longitude, body.speed);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff')
  @Post()
  async create(@Body() dto: CreateBusDto): Promise<BusEntity> {
    return this.busesService.create(dto);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff')
  @Patch(':id')
  async update(@Param('id') id: string, @Body() dto: UpdateBusDto): Promise<BusEntity> {
    return this.busesService.update(id, dto);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin')
  @Delete(':id')
  async remove(@Param('id') id: string): Promise<{ message: string }> {
    return this.busesService.remove(id);
  }
}
