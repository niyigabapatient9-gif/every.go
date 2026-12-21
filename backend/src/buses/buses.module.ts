import { Module } from '@nestjs/common';
import { TypeOrmModule } from '@nestjs/typeorm';
import { BusesController } from './buses.controller.js';
import { BusesService } from './buses.service.js';
import { BusEntity } from './bus.entity.js';

@Module({
  imports: [TypeOrmModule.forFeature([BusEntity])],
  controllers: [BusesController],
  providers: [BusesService],
  exports: [BusesService, TypeOrmModule],
})
export class BusesModule {}
