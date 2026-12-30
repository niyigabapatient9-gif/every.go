import {
  Entity,
  PrimaryGeneratedColumn,
  Column,
  CreateDateColumn,
  UpdateDateColumn,
  DeleteDateColumn,
} from 'typeorm';

export type UserRole = 'passenger' | 'driver' | 'staff' | 'admin' | 'super_admin';

@Entity('users')
export class UserEntity {
  @PrimaryGeneratedColumn('uuid')
  id!: string;

  @Column({ unique: true })
  email!: string;

  @Column()
  name!: string;

  @Column({ nullable: true })
  phone?: string;

  @Column({ nullable: true })
  city?: string;

  @Column({ nullable: true })
  companyId?: string;

  @Column()
  passwordHash!: string;

  @Column({ default: 'passenger' })
  role!: UserRole;

  @Column({ default: 'active' })
  status!: 'active' | 'suspended';

  @CreateDateColumn()
  createdAt!: Date;

  @UpdateDateColumn()
  updatedDate!: Date;

  @DeleteDateColumn({ nullable: true })
  deletedAt?: Date;
}
