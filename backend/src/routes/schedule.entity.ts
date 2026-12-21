import { Entity, PrimaryGeneratedColumn, Column, ManyToOne, JoinColumn } from 'typeorm';
import type { RouteEntity } from './route.entity.js';

@Entity('schedules')
export class ScheduleEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column()
  routeId!: string;

  @ManyToOne('RouteEntity', (route: any) => route.schedules, { onDelete: 'CASCADE' })
  @JoinColumn({ name: 'routeId' })
  route!: RouteEntity;

  @Column()
  busNumber!: string;

  @Column()
  departureTime!: string;

  @Column('int')
  availableSeats!: number;

  @Column('int')
  totalSeats!: number;
}
