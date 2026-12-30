import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  ManyToOne,
  JoinColumn,
  DeleteDateColumn,
} from 'typeorm';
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

  @Column({ nullable: true })
  busId?: string;

  @Column({ nullable: true })
  driverId?: string;

  @Column()
  busNumber!: string;

  @Column({ nullable: true })
  departureDate?: string;

  @Column()
  departureTime!: string;

  @Column({ default: 'Today' })
  timing!: 'Right Now' | 'Today' | 'Upcoming';

  @Column({ default: 'Published' })
  status!: 'Published' | 'In progress' | 'Completed';

  @Column('int')
  availableSeats!: number;

  @Column('int')
  totalSeats!: number;

  @DeleteDateColumn({ nullable: true })
  deletedAt?: Date;
}
