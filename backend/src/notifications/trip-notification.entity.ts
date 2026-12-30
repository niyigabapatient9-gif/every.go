import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  CreateDateColumn,
  DeleteDateColumn,
} from 'typeorm';

@Entity('trip_notifications')
export class TripNotificationEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column({ nullable: true })
  scheduleId?: string;

  @Column({ nullable: true })
  companyId?: string;

  @Column({ nullable: true })
  driverId?: string;

  @Column()
  type!: string;

  @Column({ nullable: true })
  routeLabel?: string;

  @Column('text')
  message!: string;

  @Column({ nullable: true })
  updatedEta?: string;

  @Column({ default: false })
  isRead!: boolean;

  @CreateDateColumn()
  createdAt!: Date;

  @DeleteDateColumn({ nullable: true })
  deletedAt?: Date;
}
