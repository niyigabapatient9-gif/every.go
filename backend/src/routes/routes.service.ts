import { ConflictException, Injectable, NotFoundException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { RouteEntity } from './route.entity.js';
import { ScheduleEntity } from './schedule.entity.js';
import type { CreateRouteDto } from './dto/create-route.dto.js';
import type { UpdateRouteDto } from './dto/update-route.dto.js';
import type { CreateScheduleDto } from './dto/create-schedule.dto.js';
import type { UpdateScheduleDto } from './dto/update-schedule.dto.js';

@Injectable()
export class RoutesService {
  constructor(
    @InjectRepository(RouteEntity)
    private readonly routeRepository: Repository<RouteEntity>,
    @InjectRepository(ScheduleEntity)
    private readonly scheduleRepository: Repository<ScheduleEntity>,
  ) {}

  async findAllRoutes(): Promise<RouteEntity[]> {
    return this.routeRepository.find({ relations: { schedules: true } });
  }

  async findRoute(id: string): Promise<RouteEntity> {
    const route = await this.routeRepository.findOne({
      where: { id },
      relations: { schedules: true },
    });
    if (!route) {
      throw new NotFoundException(`Route with ID ${id} not found`);
    }
    return route;
  }

  async createRoute(dto: CreateRouteDto): Promise<RouteEntity> {
    const route = this.routeRepository.create(dto);
    return this.routeRepository.save(route);
  }

  async updateRoute(id: string, dto: UpdateRouteDto): Promise<RouteEntity> {
    await this.routeRepository.update(id, dto);
    return this.findRoute(id);
  }

  async removeRoute(id: string): Promise<{ message: string }> {
    const result = await this.routeRepository.delete(id);
    if (!result.affected) {
      throw new NotFoundException(`Route with ID ${id} not found`);
    }
    return { message: `Route ${id} deleted successfully` };
  }

  async findAllSchedules(routeId?: string): Promise<ScheduleEntity[]> {
    if (routeId) {
      return this.scheduleRepository.find({
        where: { routeId },
        relations: { route: true },
      });
    }
    return this.scheduleRepository.find({ relations: { route: true } });
  }

  async findSchedule(id: string): Promise<ScheduleEntity> {
    const schedule = await this.scheduleRepository.findOne({
      where: { id },
      relations: { route: true },
    });
    if (!schedule) {
      throw new NotFoundException(`Schedule with ID ${id} not found`);
    }
    return schedule;
  }

  private async ensureBusNotDoubleBooked(
    busNumber: string,
    departureDate: string | undefined,
    departureTime: string,
    excludeScheduleId?: string,
  ): Promise<void> {
    const matches = await this.scheduleRepository.find({
      where: { busNumber, departureTime },
    });
    const conflict = matches.find((s) => {
      if (excludeScheduleId && s.id === excludeScheduleId) return false;
      if (s.status === 'Completed') return false;
      if (!departureDate || !s.departureDate) return true;
      return s.departureDate === departureDate;
    });
    if (conflict) {
      throw new ConflictException(
        `Bus ${busNumber} is already scheduled at ${departureDate ?? 'this date'} ${departureTime}. Pick a different time or bus.`,
      );
    }
  }

  async createSchedule(dto: CreateScheduleDto): Promise<ScheduleEntity> {
    await this.findRoute(dto.routeId);
    await this.ensureBusNotDoubleBooked(
      dto.busNumber,
      dto.departureDate,
      dto.departureTime,
    );
    const schedule = this.scheduleRepository.create({
      ...dto,
      availableSeats: dto.totalSeats,
    });
    return this.scheduleRepository.save(schedule);
  }

  async updateSchedule(
    id: string,
    dto: UpdateScheduleDto,
  ): Promise<ScheduleEntity> {
    const existing = await this.findSchedule(id);
    if (dto.routeId) {
      await this.findRoute(dto.routeId);
    }
    const nextBusNumber = dto.busNumber ?? existing.busNumber;
    const nextDate = dto.departureDate ?? existing.departureDate;
    const nextTime = dto.departureTime ?? existing.departureTime;
    const nextStatus = dto.status ?? existing.status;

    if (nextStatus !== 'Completed') {
      await this.ensureBusNotDoubleBooked(nextBusNumber, nextDate, nextTime, id);
    }

    await this.scheduleRepository.update(id, dto);
    return this.findSchedule(id);
  }

  async removeSchedule(id: string): Promise<{ message: string }> {
    const result = await this.scheduleRepository.delete(id);
    if (!result.affected) {
      throw new NotFoundException(`Schedule with ID ${id} not found`);
    }
    return { message: `Schedule ${id} deleted successfully` };
  }
}
