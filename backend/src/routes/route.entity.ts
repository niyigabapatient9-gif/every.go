import { Entity, PrimaryGeneratedColumn, Column, OneToMany } from 'typeorm';
import { ScheduleEntity } from './schedule.entity.js';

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

  @OneToMany(() => ScheduleEntity, (schedule) => schedule.route, { cascade: true })
  schedules!: ScheduleEntity[];
}
