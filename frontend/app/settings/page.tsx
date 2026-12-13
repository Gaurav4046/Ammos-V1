'use client';

import React, { useState, useEffect } from 'react';
import { AppLayout } from '../../components/AppLayout';
import { Settings, Cpu, Key, Shield, FileCode2, Lock, Unlock, Check, Eye, EyeOff, Save, ShieldAlert, Sparkles, User, Users, UserPlus, Power, Activity } from 'lucide-react';
import { useToast } from '../../components/ToastContext';
import { SecurityLockModal } from '../../components/SecurityLockModal';
import { useAuth } from '../../context/AuthContext';
import { getBackendHost } from '../../utils/apiHost';


interface UserRecord {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  company?: string;
  timezone?: string;
  created_at?: string;
}

export default function SettingsPage() {
  const { showToast } = useToast();
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState<'profile' | 'security_user' | 'users' | 'system' | 'secrets' | 'env'>('profile');
  const [isUnlocked, setIsUnlocked] = useState(false);
  const [lockModalOpen, setLockModalOpen] = useState(false);
  const [showKeySecret, setShowKeySecret] = useState<Record<string, boolean>>({});

  // User Profile Form State
  const [fullName, setFullName] = useState(user?.full_name || 'Gaurav (CEO & Owner)');
  const [company, setCompany] = useState('YDB AI Enterprise');
  const [timezone, setTimezone] = useState('UTC');
  const [currency, setCurrency] = useState('USD');
  const [language, setLanguage] = useState('en');
  const [profilePhoto, setProfilePhoto] = useState('');
  const [savingProfile, setSavingProfile] = useState(false);

  // Change Password State
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [savingPassword, setSavingPassword] = useState(false);

  // Users Directory & Creation State (CEO)
  const [userList, setUserList] = useState<UserRecord[]>([]);
  const [loadingUsers, setLoadingUsers] = useState(false);
  const [createUserModalOpen, setCreateUserModalOpen] = useState(false);
  const [newUserEmail, setNewUserEmail] = useState('');
  const [newUserPassword, setNewUserPassword] = useState('');
  const [newUserFullName, setNewUserFullName] = useState('');
  const [newUserRole, setNewUserRole] = useState<'ADMIN' | 'MANAGER' | 'EMPLOYEE'>('EMPLOYEE');

  // API Secrets & Critical Config State (loaded dynamically from /api/v1/settings/secrets)
  const [secrets, setSecrets] = useState<Array<{ provider: string; key: string | null; category: string; status: string }>>([]);

  const fetchSecretsStatus = async () => {
    if (user?.role !== 'CEO') return;
    const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
    if (!storedToken) return;
    try {
      const res = await fetch(`${getBackendHost()}/api/v1/settings/secrets`, {
        headers: { Authorization: `Bearer ${storedToken}` }
      });
      if (res.ok) {
        const data = await res.json();
        setSecrets(data.secrets || []);
      }
    } catch {
      setSecrets([]);
    }
  };

  const fetchUsers = async () => {
    if (user?.role !== 'CEO' && user?.role !== 'ADMIN') return;
    const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
    if (!storedToken) return;
    setLoadingUsers(true);
    try {
      const res = await fetch(`${getBackendHost()}/api/v1/auth/users`, {
        headers: { Authorization: `Bearer ${storedToken}` }
      });
      if (res.ok) {
        setUserList(await res.json());
      }
    } catch {
      showToast('Error', 'Unable to load organization users from backend.', 'error');
    } finally {
      setLoadingUsers(false);
    }
  };

  useEffect(() => {
    if (activeTab === 'users') {
      fetchUsers();
    } else if (activeTab === 'secrets') {
      fetchSecretsStatus();
    }
  }, [activeTab]);

  const handleProfileSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingProfile(true);
    try {
      const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
      const res = await fetch(`${getBackendHost()}/api/v1/auth/profile`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${storedToken}`
        },
        body: JSON.stringify({
          full_name: fullName,
          company,
          timezone,
          currency,
          language,
          profile_photo: profilePhoto
        })
      });

      if (res.ok) {
        showToast('Profile Updated', 'Your user profile details have been saved successfully.', 'success');
      } else {
        showToast('Update Failed', 'Failed to save profile changes.', 'error');
      }
    } catch {
      showToast('Error', 'Connection error while saving profile.', 'error');
    } finally {
      setSavingProfile(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    if (newPassword !== confirmPassword) {
      showToast('Validation Error', 'New passwords do not match.', 'error');
      return;
    }
    if (newPassword.length < 8) {
      showToast('Validation Error', 'Password must be at least 8 characters long.', 'error');
      return;
    }

    setSavingPassword(true);
    try {
      const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
      const res = await fetch(`${getBackendHost()}/api/v1/auth/change-password`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${storedToken}`
        },
        body: JSON.stringify({
          current_password: currentPassword,
          new_password: newPassword
        })
      });

      if (res.ok) {
        showToast('Password Changed', 'Your security password has been updated.', 'success');
        setCurrentPassword('');
        setNewPassword('');
        setConfirmPassword('');
      } else {
        const err = await res.json();
        showToast('Password Error', err.message || 'Current password is incorrect.', 'error');
      }
    } catch {
      showToast('Error', 'Failed to submit password change.', 'error');
    } finally {
      setSavingPassword(false);
    }
  };

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
      const res = await fetch(`${getBackendHost()}/api/v1/auth/users/create`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${storedToken}`
        },
        body: JSON.stringify({
          email: newUserEmail,
          password: newUserPassword,
          full_name: newUserFullName,
          role: newUserRole
        })
      });

      if (res.ok) {
        showToast('User Created', `Account ${newUserEmail} created as ${newUserRole}.`, 'success');
        setCreateUserModalOpen(false);
        setNewUserEmail('');
        setNewUserPassword('');
        setNewUserFullName('');
        fetchUsers();
      } else {
        const err = await res.json();
        showToast('Creation Failed', err.message || 'Failed to create user account.', 'error');
      }
    } catch {
      showToast('Error', 'Connection failure creating user.', 'error');
    }
  };

  const handleToggleUserStatus = async (targetEmail: string, currentActive: boolean) => {
    try {
      const storedToken = localStorage.getItem('ammos_auth_token') || sessionStorage.getItem('ammos_auth_token');
      const res = await fetch(`${getBackendHost()}/api/v1/auth/users/status`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${storedToken}`
        },
        body: JSON.stringify({
          target_email: targetEmail,
          is_active: !currentActive
        })
      });

      if (res.ok) {
        showToast('Status Updated', `User ${targetEmail} status changed.`, 'success');
        fetchUsers();
      } else {
        showToast('Action Denied', 'CEO permission required or cannot modify CEO account.', 'error');
      }
    } catch {
      showToast('Error', 'Failed to toggle status.', 'error');
    }
  };

  const calculatePasswordStrength = (pwd: string) => {
    let score = 0;
    if (pwd.length >= 8) score += 25;
    if (pwd.length >= 12) score += 25;
    if (/[A-Z]/.test(pwd) && /[0-9]/.test(pwd)) score += 25;
    if (/[^A-Za-z0-9]/.test(pwd)) score += 25;
    return score;
  };

  return (
    <AppLayout title="Profile & Enterprise Security Settings">
      <div className="space-y-6 max-w-6xl mx-auto selection:bg-[#D4AF37] selection:text-navy-950">
        
        {/* Navigation Tabs */}
        <div className="flex border-b border-[#D4AF37]/20 space-x-4 overflow-x-auto pb-2">
          <button
            onClick={() => setActiveTab('profile')}
            className={`flex items-center gap-2 px-4 py-2 text-xs font-bold uppercase tracking-wider rounded-xl transition-all cursor-pointer ${
              activeTab === 'profile'
                ? 'bg-[#D4AF37]/20 text-[#D4AF37] border border-[#D4AF37]/40 shadow-lg'
                : 'text-slate-400 hover:text-white hover:bg-slate-800/40'
            }`}
          >
            <User className="w-4 h-4" /> User Profile
          </button>
          <button
            onClick={() => setActiveTab('security_user')}
            className={`flex items-center gap-2 px-4 py-2 text-xs font-bold uppercase tracking-wider rounded-xl transition-all cursor-pointer ${
              activeTab === 'security_user'
                ? 'bg-[#D4AF37]/20 text-[#D4AF37] border border-[#D4AF37]/40 shadow-lg'
                : 'text-slate-400 hover:text-white hover:bg-slate-800/40'
            }`}
          >
            <Lock className="w-4 h-4" /> Security & Password
          </button>
          {user?.role === 'CEO' && (
            <button
              onClick={() => setActiveTab('users')}
              className={`flex items-center gap-2 px-4 py-2 text-xs font-bold uppercase tracking-wider rounded-xl transition-all cursor-pointer ${
                activeTab === 'users'
                  ? 'bg-[#D4AF37]/20 text-[#D4AF37] border border-[#D4AF37]/40 shadow-lg'
                  : 'text-slate-400 hover:text-white hover:bg-slate-800/40'
              }`}
            >
              <Users className="w-4 h-4" /> Users & Access (CEO)
            </button>
          )}
          <button
            onClick={() => setActiveTab('secrets')}
            className={`flex items-center gap-2 px-4 py-2 text-xs font-bold uppercase tracking-wider rounded-xl transition-all cursor-pointer ${
              activeTab === 'secrets'
                ? 'bg-[#D4AF37]/20 text-[#D4AF37] border border-[#D4AF37]/40 shadow-lg'
                : 'text-slate-400 hover:text-white hover:bg-slate-800/40'
            }`}
          >
            <Key className="w-4 h-4" /> API Keys & Secrets
          </button>
        </div>

        {/* TAB 1: User Profile */}
        {activeTab === 'profile' && (
          <div className="bg-[#0D192E]/90 border border-[#D4AF37]/30 rounded-2xl p-6 backdrop-blur-xl shadow-xl space-y-6">
            <div className="flex justify-between items-center pb-4 border-b border-gray-800">
              <div>
                <h3 className="text-lg font-bold text-white">Profile Information</h3>
                <p className="text-xs text-gray-400">Manage your executive identity and platform preferences.</p>
              </div>
              <span className="px-3 py-1 bg-[#D4AF37]/10 text-[#D4AF37] border border-[#D4AF37]/40 rounded-full text-xs font-black uppercase tracking-wider">
                Role: {user?.role || 'CEO'} (Read-Only)
              </span>
            </div>

            <form onSubmit={handleProfileSave} className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label className="block text-xs font-bold text-gray-300 uppercase mb-2">Full Name</label>
                <input
                  type="text"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="w-full bg-[#08111F] border border-gray-800 rounded-xl px-4 py-2.5 text-white text-sm focus:border-[#D4AF37] focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-gray-300 uppercase mb-2">Account Email (Server Controlled)</label>
                <input
                  type="email"
                  value={user?.email || 'ceo@ydb.ai'}
                  disabled
                  className="w-full bg-[#08111F]/50 border border-gray-800 rounded-xl px-4 py-2.5 text-gray-400 text-sm cursor-not-allowed"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-gray-300 uppercase mb-2">Company Name</label>
                <input
                  type="text"
                  value={company}
                  onChange={(e) => setCompany(e.target.value)}
                  className="w-full bg-[#08111F] border border-gray-800 rounded-xl px-4 py-2.5 text-white text-sm focus:border-[#D4AF37] focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-gray-300 uppercase mb-2">Timezone</label>
                <select
                  value={timezone}
                  onChange={(e) => setTimezone(e.target.value)}
                  className="w-full bg-[#08111F] border border-gray-800 rounded-xl px-4 py-2.5 text-white text-sm focus:border-[#D4AF37] focus:outline-none"
                >
                  <option value="UTC">UTC (Coordinated Universal Time)</option>
                  <option value="US/Eastern">US/Eastern (EST)</option>
                  <option value="US/Pacific">US/Pacific (PST)</option>
                  <option value="Asia/Kolkata">Asia/Kolkata (IST)</option>
                </select>
              </div>

              <div className="md:col-span-2 flex justify-end">
                <button
                  type="submit"
                  disabled={savingProfile}
                  className="px-6 py-2.5 bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-bold rounded-xl text-xs uppercase tracking-wider shadow-lg hover:scale-105 transition-all cursor-pointer"
                >
                  {savingProfile ? 'Saving Profile...' : 'Save Profile Changes'}
                </button>
              </div>
            </form>
          </div>
        )}

        {/* TAB 2: Security & Password */}
        {activeTab === 'security_user' && (
          <div className="bg-[#0D192E]/90 border border-[#D4AF37]/30 rounded-2xl p-6 backdrop-blur-xl shadow-xl space-y-6">
            <div className="pb-4 border-b border-gray-800">
              <h3 className="text-lg font-bold text-white">Security & Password Management</h3>
              <p className="text-xs text-gray-400">Change your password and manage active authentication sessions.</p>
            </div>

            <form onSubmit={handleChangePassword} className="space-y-4 max-w-md">
              <div>
                <label className="block text-xs font-bold text-gray-300 uppercase mb-2">Current Password</label>
                <input
                  type="password"
                  value={currentPassword}
                  onChange={(e) => setCurrentPassword(e.target.value)}
                  required
                  className="w-full bg-[#08111F] border border-gray-800 rounded-xl px-4 py-2.5 text-white text-sm focus:border-[#D4AF37] focus:outline-none"
                />
              </div>

              <div>
                <label className="block text-xs font-bold text-gray-300 uppercase mb-2">New Password</label>
                <input
                  type="password"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  required
                  className="w-full bg-[#08111F] border border-gray-800 rounded-xl px-4 py-2.5 text-white text-sm focus:border-[#D4AF37] focus:outline-none"
                />
                {newPassword && (
                  <div className="mt-2">
                    <div className="flex justify-between text-[10px] text-gray-400 font-bold mb-1">
                      <span>Password Strength</span>
                      <span>{calculatePasswordStrength(newPassword)}%</span>
                    </div>
                    <div className="w-full bg-gray-800 h-1.5 rounded-full overflow-hidden">
                      <div
                        className={`h-full transition-all duration-300 ${
                          calculatePasswordStrength(newPassword) >= 75
                            ? 'bg-emerald-400'
                            : calculatePasswordStrength(newPassword) >= 50
                            ? 'bg-amber-400'
                            : 'bg-red-400'
                        }`}
                        style={{ width: `${calculatePasswordStrength(newPassword)}%` }}
                      />
                    </div>
                  </div>
                )}
              </div>

              <div>
                <label className="block text-xs font-bold text-gray-300 uppercase mb-2">Confirm New Password</label>
                <input
                  type="password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  required
                  className="w-full bg-[#08111F] border border-gray-800 rounded-xl px-4 py-2.5 text-white text-sm focus:border-[#D4AF37] focus:outline-none"
                />
              </div>

              <button
                type="submit"
                disabled={savingPassword}
                className="px-6 py-2.5 bg-gradient-to-r from-[#F5E5A3] via-[#D4AF37] to-[#AA7C11] text-navy-950 font-bold rounded-xl text-xs uppercase tracking-wider shadow-lg hover:scale-105 transition-all cursor-pointer"
              >
                {savingPassword ? 'Updating Password...' : 'Update Password'}
              </button>
            </form>
          </div>
        )}

        {/* TAB 3: Users & Access (CEO Only) */}
        {activeTab === 'users' && user?.role === 'CEO' && (
          <div className="bg-[#0D192E]/90 border border-[#D4AF37]/30 rounded-2xl p-6 backdrop-blur-xl shadow-xl space-y-6">
            <div className="flex justify-between items-center pb-4 border-b border-gray-800">
              <div>
                <h3 className="text-lg font-bold text-white">Users & Role Access Control</h3>
                <p className="text-xs text-gray-400">CEO Authority: Provision accounts, assign roles, and manage system access.</p>
              </div>
              <button
                onClick={() => setCreateUserModalOpen(true)}
                className="flex items-center gap-2 px-4 py-2 bg-[#D4AF37]/10 text-[#D4AF37] border border-[#D4AF37]/50 rounded-xl text-xs font-bold uppercase tracking-wider hover:bg-[#D4AF37]/20 transition-all cursor-pointer"
              >
                <UserPlus className="w-4 h-4" /> Provision New User
              </button>
            </div>

            {/* Users List Table */}
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-gray-300">
                <thead className="bg-[#08111F] text-xs uppercase text-gray-400 border-b border-gray-800">
                  <tr>
                    <th className="p-3">User</th>
                    <th className="p-3">Role</th>
                    <th className="p-3">Status</th>
                    <th className="p-3">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-800">
                  {userList.map((u) => (
                    <tr key={u.email} className="hover:bg-gray-800/30">
                      <td className="p-3">
                        <div className="font-bold text-white">{u.full_name || u.email.split('@')[0]}</div>
                        <div className="text-xs text-gray-400">{u.email}</div>
                      </td>
                      <td className="p-3">
                        <span className={`px-2.5 py-0.5 text-[10px] font-bold rounded-full border ${
                          u.role === 'CEO'
                            ? 'bg-[#D4AF37]/10 text-[#D4AF37] border-[#D4AF37]/40'
                            : u.role === 'ADMIN'
                            ? 'bg-blue-500/10 text-blue-400 border-blue-500/40'
                            : 'bg-emerald-500/10 text-emerald-400 border-emerald-500/40'
                        }`}>
                          {u.role}
                        </span>
                      </td>
                      <td className="p-3">
                        <span className={`px-2 py-0.5 text-[10px] font-bold rounded ${u.is_active ? 'bg-emerald-500/10 text-emerald-400' : 'bg-red-500/10 text-red-400'}`}>
                          {u.is_active ? 'ACTIVE' : 'DISABLED'}
                        </span>
                      </td>
                      <td className="p-3">
                        {u.role !== 'CEO' && (
                          <button
                            onClick={() => handleToggleUserStatus(u.email, u.is_active)}
                            className="flex items-center gap-1.5 px-3 py-1 bg-gray-800 hover:bg-gray-700 text-xs font-semibold text-white rounded-lg transition-all cursor-pointer"
                          >
                            <Power className="w-3.5 h-3.5" /> {u.is_active ? 'Disable' : 'Enable'}
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Create User Modal */}
            {createUserModalOpen && (
              <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
                <div className="bg-[#0D192E] border border-[#D4AF37]/30 rounded-2xl p-6 max-w-md w-full space-y-4 shadow-2xl">
                  <h3 className="text-lg font-bold text-white">Provision New Organization User</h3>
                  <form onSubmit={handleCreateUser} className="space-y-4">
                    <div>
                      <label className="block text-xs font-bold text-gray-300 uppercase mb-1">Email</label>
                      <input
                        type="email"
                        value={newUserEmail}
                        onChange={(e) => setNewUserEmail(e.target.value)}
                        required
                        className="w-full bg-[#08111F] border border-gray-800 rounded-xl px-4 py-2 text-white text-sm"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-bold text-gray-300 uppercase mb-1">Full Name</label>
                      <input
                        type="text"
                        value={newUserFullName}
                        onChange={(e) => setNewUserFullName(e.target.value)}
                        required
                        className="w-full bg-[#08111F] border border-gray-800 rounded-xl px-4 py-2 text-white text-sm"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-bold text-gray-300 uppercase mb-1">Password</label>
                      <input
                        type="password"
                        value={newUserPassword}
                        onChange={(e) => setNewUserPassword(e.target.value)}
                        required
                        className="w-full bg-[#08111F] border border-gray-800 rounded-xl px-4 py-2 text-white text-sm"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-bold text-gray-300 uppercase mb-1">Role Assignment</label>
                      <select
                        value={newUserRole}
                        onChange={(e) => setNewUserRole(e.target.value as any)}
                        className="w-full bg-[#08111F] border border-gray-800 rounded-xl px-4 py-2 text-white text-sm"
                      >
                        <option value="EMPLOYEE">EMPLOYEE</option>
                        <option value="MANAGER">MANAGER</option>
                        <option value="ADMIN">ADMIN</option>
                      </select>
                    </div>
                    <div className="flex justify-end gap-3 pt-2">
                      <button
                        type="button"
                        onClick={() => setCreateUserModalOpen(false)}
                        className="px-4 py-2 text-xs font-bold text-gray-400 uppercase"
                      >
                        Cancel
                      </button>
                      <button
                        type="submit"
                        className="px-5 py-2 bg-[#D4AF37] text-navy-950 text-xs font-bold uppercase rounded-xl"
                      >
                        Create Account
                      </button>
                    </div>
                  </form>
                </div>
              </div>
            )}
          </div>
        )}

        {/* TAB 4: API Keys & Secrets */}
        {activeTab === 'secrets' && (
          <div className="bg-[#0D192E]/90 border border-[#D4AF37]/30 rounded-2xl p-6 backdrop-blur-xl shadow-xl space-y-4">
            <h3 className="text-lg font-bold text-white">System API Keys & Encryption Secrets</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-gray-300">
                <thead className="bg-[#08111F] text-xs uppercase text-gray-400 border-b border-gray-800">
                  <tr>
                    <th className="p-3">Provider</th>
                    <th className="p-3">Category</th>
                    <th className="p-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-800">
                  {secrets.map((s) => (
                    <tr key={s.provider} className="hover:bg-gray-800/30">
                      <td className="p-3 font-semibold text-white">{s.provider}</td>
                      <td className="p-3 text-gray-400">{s.category}</td>
                      <td className="p-3 text-emerald-400 font-bold">{s.status}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

      </div>
    </AppLayout>
  );
}
