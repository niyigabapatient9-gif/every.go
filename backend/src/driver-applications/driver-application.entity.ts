import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  CreateDateColumn,
  UpdateDateColumn,
  DeleteDateColumn,
} from 'typeorm';

@Entity('driver_applications')
export class DriverApplicationEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column()
  fullName!: string;

  @Column()
  email!: string;

  @Column()
  phone!: string;

  @Column({ nullable: true })
  licenceNumber?: string;

  @Column({ nullable: true })
  licenceCategory?: string;

  @Column({ nullable: true })
  companyId?: string;

  @Column({ nullable: true })
  requestedPlate?: string;

  @Column({ default: 'Pending' })
  status!: 'Pending' | 'Approved' | 'Rejected';

  @CreateDateColumn()
  createdAt!: Date;

  @UpdateDateColumn()
  updatedAt!: Date;

  @DeleteDateColumn({ nullable: true })
  deletedAt?: Date;
}
