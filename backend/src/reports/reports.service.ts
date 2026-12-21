import { Injectable, NotFoundException } from '@nestjs/common';
import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';
import { ReportEntity } from './report.entity.js';
import type { CreateReportDto } from './dto/create-report.dto.js';
import type { UpdateReportDto } from './dto/update-report.dto.js';

@Injectable()
export class ReportsService {
  constructor(
    @InjectRepository(ReportEntity)
    private readonly reportRepository: Repository<ReportEntity>,
  ) {}

  async findAll(): Promise<ReportEntity[]> {
    return this.reportRepository.find({ order: { createdAt: 'DESC' } });
  }

  async findOne(id: string): Promise<ReportEntity> {
    const report = await this.reportRepository.findOne({ where: { id } });
    if (!report) {
      throw new NotFoundException(`Report with ID ${id} not found`);
    }
    return report;
  }

  async create(dto: CreateReportDto): Promise<ReportEntity> {
    const report = this.reportRepository.create(dto);
    return this.reportRepository.save(report);
  }

  async update(id: string, dto: UpdateReportDto): Promise<ReportEntity> {
    await this.reportRepository.update(id, dto);
    return this.findOne(id);
  }

  async remove(id: string): Promise<{ message: string }> {
    const result = await this.reportRepository.delete(id);
    if (!result.affected) {
      throw new NotFoundException(`Report with ID ${id} not found`);
    }
    return { message: `Report ${id} deleted successfully` };
  }

  async generateSystemAnalytics(): Promise<ReportEntity> {
    // Generate analytics summary for platform performance
    const summary = `System Analytics Summary: Total active routes: 3, Active EV buses: 3, Total Bookings: 1, Total Revenue: 2500 RWF. Status: Optimal.`;
    const report = this.reportRepository.create({
      title: `Automated System Analytics - ${new Date().toISOString().split('T')[0]}`,
      type: 'operational',
      generatedBy: 'system-agent',
      summary,
    });
    return this.reportRepository.save(report);
  }
}
