import { Entity, PrimaryGeneratedColumn, Column, CreateDateColumn } from 'typeorm';

@Entity('bookings')
export class BookingEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column()
  userId!: string;

  @Column()
  scheduleId!: string;

  @Column('int')
  seatNumber!: number;

  @Column({ default: 'confirmed' })
  status!: 'pending' | 'confirmed' | 'cancelled';

  @Column('float')
  amountPaid!: number;

  @Column()
  paymentMethod!: 'momo' | 'card' | 'cash';

  @CreateDateColumn()
  createdAt!: Date;
}
