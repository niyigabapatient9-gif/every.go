import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  CreateDateColumn,
  UpdateDateColumn,
} from 'typeorm';

@Entity('payments')
export class PaymentEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column()
  bookingId!: string;

  @Column({ nullable: true })
  userId?: string;

  @Column({ unique: true, nullable: true })
  transactionRef?: string;

  @Column()
  method!: 'momo' | 'airtel' | 'card' | 'cash';

  @Column('float')
  amount!: number;

  @Column({ default: 'RWF' })
  currency!: string;

  @Column({ default: 'pending' })
  status!: 'pending' | 'paid' | 'failed' | 'refunded';

  @CreateDateColumn()
  createdAt!: Date;

  @UpdateDateColumn()
  updatedAt!: Date;
}
