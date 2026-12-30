import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  CreateDateColumn,
  UpdateDateColumn,
  DeleteDateColumn,
} from 'typeorm';

@Entity('support_tickets')
export class SupportTicketEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column({ unique: true, nullable: true })
  ticketCode?: string;

  @Column({ nullable: true })
  userId?: string;

  @Column({ nullable: true })
  companyId?: string;

  @Column()
  category!: string;

  @Column('text')
  message!: string;

  @Column({ default: 'Company Admin' })
  owner!: 'Company Admin' | 'Platform Support';

  @Column({ default: 'Pending' })
  status!: 'Pending' | 'In Progress' | 'Resolved' | 'Escalated';

  @CreateDateColumn()
  createdAt!: Date;

  @UpdateDateColumn()
  updatedAt!: Date;

  @DeleteDateColumn({ nullable: true })
  deletedAt?: Date;
}
