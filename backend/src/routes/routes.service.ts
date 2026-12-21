import { Injectable, NotFoundException } from '@nestjs/common';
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

  async createSchedule(dto: CreateScheduleDto): Promise<ScheduleEntity> {
    await this.findRoute(dto.routeId);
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
    if (dto.routeId) {
      await this.findRoute(dto.routeId);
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
