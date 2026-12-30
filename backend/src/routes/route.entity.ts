import { Entity, PrimaryGeneratedColumn, Column, OneToMany, DeleteDateColumn } from 'typeorm';
import type { ScheduleEntity } from './schedule.entity.js';

@Entity('routes')
export class RouteEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column()
  origin!: string;

  @Column()
  destination!: string;

  @Column('float')
  distanceKm!: number;

  @Column('int')
  estimatedMinutes!: number;

  @Column('float')
  fareAmount!: number;

  @Column({ nullable: true })
  companyId?: string;

  @OneToMany('ScheduleEntity', (schedule: any) => schedule.route, { cascade: true })
  schedules!: ScheduleEntity[];

  @DeleteDateColumn({ nullable: true })
  deletedAt?: Date;
}
