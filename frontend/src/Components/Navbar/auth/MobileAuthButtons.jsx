const MobileAuthButtons = ({ isAuthenticated, setIsOpen, onLoginClick, onSignupClick, onLogoutClick }) => (
  <div className="pt-2 flex flex-col space-y-2 w-full">
    {isAuthenticated ? (
      <>
        <button
          type="button"
          onClick={() => {
            if (onLogoutClick) onLogoutClick();
            setIsOpen(false);
          }}
          className="text-white hover:bg-emerald-600 block px-3 py-2 rounded-md text-base font-medium transition-all duration-500 text-left"
        >
          로그아웃
        </button>
      </>
    ) : (
      <>
        <button
          type="button"
          onClick={() => {
            if (onLoginClick) onLoginClick();
            setIsOpen(false);
          }}
          className="text-white hover:bg-emerald-600 block px-3 py-2 rounded-md text-base font-medium transition-all duration-500 text-left"
        >
          로그인
        </button>
        <button
          type="button"
          onClick={() => {
            if (onSignupClick) onSignupClick();
            setIsOpen(false);
          }}
          className="text-white hover:bg-emerald-600 block px-3 py-2 rounded-md text-base font-medium transition-all duration-500 text-left"
        >
          회원가입
        </button>
      </>
    )}
  </div>
);

export default MobileAuthButtons;