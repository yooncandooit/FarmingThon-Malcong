import UserShell from '@/layouts/userShell';

export default function UserLayout({ children }: LayoutProps<'/'>) {
  return <UserShell>{children}</UserShell>;
}
