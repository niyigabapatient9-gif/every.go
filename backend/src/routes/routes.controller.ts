import {
  Controller,
  Get,
  Param,
  Post,
  Patch,
  Delete,
  Body,
  Query,
  UseGuards,
} from '@nestjs/common';
import { RoutesService } from './routes.service.js';
import { CreateRouteDto } from './dto/create-route.dto.js';
import { UpdateRouteDto } from './dto/update-route.dto.js';
import { CreateScheduleDto } from './dto/create-schedule.dto.js';
import { UpdateScheduleDto } from './dto/update-schedule.dto.js';
import { JwtAuthGuard } from '../auth/jwt-auth.guard.js';
import { RolesGuard } from '../auth/roles.guard.js';
import { Roles } from '../auth/roles.decorator.js';
import type { RouteEntity } from './route.entity.js';
import type { ScheduleEntity } from './schedule.entity.js';

@Controller('routes')
export class RoutesController {
  constructor(private readonly routesService: RoutesService) {}

  @Get()
  async findAllRoutes(): Promise<RouteEntity[]> {
    return this.routesService.findAllRoutes();
  }

  @Get(':id')
  async findRoute(@Param('id') id: string): Promise<RouteEntity> {
    return this.routesService.findRoute(id);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff')
  @Post()
  async createRoute(@Body() dto: CreateRouteDto): Promise<RouteEntity> {
    return this.routesService.createRoute(dto);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff')
  @Patch(':id')
  async updateRoute(
    @Param('id') id: string,
    @Body() dto: UpdateRouteDto,
  ): Promise<RouteEntity> {
    return this.routesService.updateRoute(id, dto);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin')
  @Delete(':id')
  async removeRoute(@Param('id') id: string): Promise<{ message: string }> {
    return this.routesService.removeRoute(id);
  }

  @Get('schedules/all')
  async findAllSchedules(
    @Query('routeId') routeId?: string,
  ): Promise<ScheduleEntity[]> {
    return this.routesService.findAllSchedules(routeId);
  }

  @Get('schedules/:id')
  async findSchedule(@Param('id') id: string): Promise<ScheduleEntity> {
    return this.routesService.findSchedule(id);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff')
  @Post('schedules')
  async createSchedule(
    @Body() dto: CreateScheduleDto,
  ): Promise<ScheduleEntity> {
    return this.routesService.createSchedule(dto);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin', 'staff', 'driver')
  @Patch('schedules/:id')
  async updateSchedule(
    @Param('id') id: string,
    @Body() dto: UpdateScheduleDto,
  ): Promise<ScheduleEntity> {
    return this.routesService.updateSchedule(id, dto);
  }

  @UseGuards(JwtAuthGuard, RolesGuard)
  @Roles('admin', 'super_admin')
  @Delete('schedules/:id')
  async removeSchedule(@Param('id') id: string): Promise<{ message: string }> {
    return this.routesService.removeSchedule(id);
  }
}
