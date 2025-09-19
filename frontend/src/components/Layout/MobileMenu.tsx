import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';

const MobileMenu: React.FC = () => {
  const { isAuthenticated, user } = useAuth();

  return (
    <div className="lg:hidden">
      {/* Mobile menu implementation will be handled by Header component */}
    </div>
  );
};

export default MobileMenu;

