import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  CreateDateColumn,
  DeleteDateColumn,
} from 'typeorm';

@Entity('bookings')
export class BookingEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column({ unique: true, nullable: true })
  bookingRef?: string;

  @Column()
  userId!: string;

  @Column()
  scheduleId!: string;

  @Column('int')
  seatNumber!: number;

  @Column({ nullable: true })
  seatLabel?: string;

  @Column({ nullable: true })
  qrToken?: string;

  @Column({ default: 'confirmed' })
  status!: 'pending' | 'confirmed' | 'cancelled' | 'completed';

  @Column('float')
  amountPaid!: number;

  @Column()
  paymentMethod!: 'momo' | 'airtel' | 'card' | 'cash';

  @CreateDateColumn()
  createdAt!: Date;

  @DeleteDateColumn({ nullable: true })
  deletedAt?: Date;
}
