import {
  BadRequestException,
  ConflictException,
  Injectable,
  NotFoundException,
} from '@nestjs/common';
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

  private async ensureDriverAvailable(driverId: string, excludeBusId?: string): Promise<void> {
    const existing = await this.busRepository.findOne({ where: { driverId } });
    if (existing && existing.id !== excludeBusId) {
      throw new ConflictException(
        `This driver is already assigned to bus ${existing.plateNumber}. One driver cannot be assigned to two buses.`,
      );
    }
  }

  async create(dto: CreateBusDto): Promise<BusEntity> {
    if (dto.driverId) {
      await this.ensureDriverAvailable(dto.driverId);
    }
    if (dto.status === 'active' && !dto.driverId) {
      throw new BadRequestException('Assign a driver before activating this bus.');
    }
    const bus = this.busRepository.create({
      ...dto,
      status: dto.driverId ? dto.status : dto.status === 'active' ? 'idle' : dto.status,
    });
    return this.busRepository.save(bus);
  }

  async update(id: string, dto: UpdateBusDto): Promise<BusEntity> {
    const existing = await this.findOne(id);
    const nextDriverId = dto.driverId !== undefined ? dto.driverId : existing.driverId;
    const nextStatus = dto.status !== undefined ? dto.status : existing.status;

    if (nextDriverId) {
      await this.ensureDriverAvailable(nextDriverId, id);
    }

    if (nextStatus === 'active' && !nextDriverId) {
      throw new BadRequestException('Assign a driver before activating this bus.');
    }

    await this.busRepository.update(id, dto);
    return this.findOne(id);
  }

  async updateLocation(id: string, lat: number, lng: number, speed: number): Promise<BusEntity> {
    const bus = await this.findOne(id);
    bus.latitude = lat;
    bus.longitude = lng;
    bus.speed = speed;
    return this.busRepository.save(bus);
  }

  async getLocation(id: string): Promise<{ latitude?: number; longitude?: number; speed?: number }> {
    const bus = await this.findOne(id);
    return { latitude: bus.latitude, longitude: bus.longitude, speed: bus.speed };
  }

  async remove(id: string): Promise<{ message: string }> {
    const result = await this.busRepository.delete(id);
    if (!result.affected) {
      throw new NotFoundException(`Bus with ID ${id} not found`);
    }
    return { message: `Bus ${id} deleted successfully` };
  }
}
