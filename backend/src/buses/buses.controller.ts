import { Controller, Get, Param, Post, Patch, Delete, Body } from '@nestjs/common';
import { BusesService } from './buses.service.js';
import { CreateBusDto } from './dto/create-bus.dto.js';
import { UpdateBusDto } from './dto/update-bus.dto.js';
import type { BusEntity } from './bus.entity.js';

@Controller('buses')
export class BusesController {
  constructor(private readonly busesService: BusesService) {}

  @Get()
  async findAll(): Promise<BusEntity[]> {
    return this.busesService.findAll();
  }

  @Get(':id')
  async findOne(@Param('id') id: string): Promise<BusEntity> {
    return this.busesService.findOne(id);
  }

  @Post()
  async create(@Body() dto: CreateBusDto): Promise<BusEntity> {
    return this.busesService.create(dto);
  }

  @Patch(':id')
  async update(@Param('id') id: string, @Body() dto: UpdateBusDto): Promise<BusEntity> {
    return this.busesService.update(id, dto);
  }

  @Delete(':id')
  async remove(@Param('id') id: string): Promise<{ message: string }> {
    return this.busesService.remove(id);
  }
}
