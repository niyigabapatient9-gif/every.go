import { Injectable, NotFoundException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { BusEntity } from './bus.entity.js';
import type { CreateBusDto } from './dto/create-bus.dto.js';
import type { UpdateBusDto } from './dto/update-bus.dto.js';

@Injectable()
export class BusesService {
  constructor(
    @InjectRepository(BusEntity)
    private readonly busRepository: Repository<BusEntity>,
  ) {}

  async findAll(): Promise<BusEntity[]> {
    return this.busRepository.find();
  }

  async findOne(id: string): Promise<BusEntity> {
    const bus = await this.busRepository.findOne({ where: { id } });
    if (!bus) {
      throw new NotFoundException(`Bus with ID ${id} not found`);
    }
    return bus;
  }

  async create(dto: CreateBusDto): Promise<BusEntity> {
    const bus = this.busRepository.create(dto);
    return this.busRepository.save(bus);
  }

  async update(id: string, dto: UpdateBusDto): Promise<BusEntity> {
    await this.busRepository.update(id, dto);
    return this.findOne(id);
  }

  async remove(id: string): Promise<{ message: string }> {
    const result = await this.busRepository.delete(id);
    if (!result.affected) {
      throw new NotFoundException(`Bus with ID ${id} not found`);
    }
    return { message: `Bus ${id} deleted successfully` };
  }
}
