import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { RoutesController } from './routes.controller.js';
import { RoutesService } from './routes.service.js';
import { RouteEntity } from './route.entity.js';
import { ScheduleEntity } from './schedule.entity.js';

@Module({
  imports: [TypeOrmModule.forFeature([RouteEntity, ScheduleEntity])],
  controllers: [RoutesController],
  providers: [RoutesService],
  exports: [RoutesService, TypeOrmModule],
})
export class RoutesModule {}
