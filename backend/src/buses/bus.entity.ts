import { Entity, PrimaryGeneratedColumn, Column, DeleteDateColumn } from 'typeorm';

@Entity('buses')
export class BusEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column({ unique: true })
  plateNumber!: string;

  @Column()
  model!: string;

  @Column('int')
  capacity!: number;

  @Column({ nullable: true })
  companyId?: string;

  @Column({ nullable: true })
  driverId?: string;

  @Column({ default: 'idle' })
  status!: 'active' | 'maintenance' | 'idle';

  @Column('float', { nullable: true })
  batteryLevel?: number;

  @Column('float', { nullable: true })
  latitude?: number;

  @Column('float', { nullable: true })
  longitude?: number;

  @Column('float', { nullable: true })
  speed?: number;

  @DeleteDateColumn({ nullable: true })
  deletedAt?: Date;
}
