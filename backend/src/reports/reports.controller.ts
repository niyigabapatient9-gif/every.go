import { Controller, Get, Param, Post, Patch, Delete, Body, UseGuards } from '@nestjs/common';
import { ReportsService } from './reports.service.js';
import { CreateReportDto } from './dto/create-report.dto.js';
import { UpdateReportDto } from './dto/update-report.dto.js';
import { JwtAuthGuard } from '../auth/jwt-auth.guard.js';
import { RolesGuard } from '../auth/roles.guard.js';
import { Roles } from '../auth/roles.decorator.js';
import type { ReportEntity } from './report.entity.js';

@UseGuards(JwtAuthGuard, RolesGuard)
@Roles('admin', 'super_admin', 'staff')
@Controller('reports')
export class ReportsController {
  constructor(private readonly reportsService: ReportsService) {}

  @Get()
  async findAll(): Promise<ReportEntity[]> {
    return this.reportsService.findAll();
  }

  @Get(':id')
  async findOne(@Param('id') id: string): Promise<ReportEntity> {
    return this.reportsService.findOne(id);
  }

  @Post()
  async create(@Body() dto: CreateReportDto): Promise<ReportEntity> {
    return this.reportsService.create(dto);
  }

  @Post('generate-analytics')
  async generateAnalytics(): Promise<ReportEntity> {
    return this.reportsService.generateSystemAnalytics();
  }

  @Patch(':id')
  async update(@Param('id') id: string, @Body() dto: UpdateReportDto): Promise<ReportEntity> {
    return this.reportsService.update(id, dto);
  }

  @Delete(':id')
  async remove(@Param('id') id: string): Promise<{ message: string }> {
    return this.reportsService.remove(id);
  }
}
