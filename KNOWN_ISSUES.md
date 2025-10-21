# Known Issues & Future Improvements

This document tracks known issues and planned improvements for the Checkers Game project.

## 🐛 Critical Issues

### Database Persistence
- **Issue**: SQLite database resets on each Railway deployment
- **Impact**: Users lose accounts after redeploys
- **Priority**: High
- **Solution**: Migrate to persistent database (PostgreSQL on Railway)
- **Status**: Open

## ⚠️ Medium Priority Issues

### WebSocket Connection Reliability
- **Issue**: Occasional WebSocket disconnections during gameplay
- **Impact**: Players may need to refresh to reconnect
- **Priority**: Medium
- **Solution**: Implement automatic reconnection logic
- **Status**: Open

### Performance Optimization
- **Issue**: Frontend bundle size could be optimized
- **Impact**: Slightly slower initial load times
- **Priority**: Medium
- **Solution**: Code splitting and lazy loading
- **Status**: Open

## 🔄 Future Enhancements

### Game Features
- [ ] Add game replay functionality
- [ ] Implement spectator mode
- [ ] Add different board themes
- [ ] Tournament bracket system
- [ ] Player statistics dashboard

### Technical Improvements
- [ ] Add comprehensive unit tests
- [ ] Implement CI/CD testing pipeline
- [ ] Add monitoring and logging
- [ ] API rate limiting
- [ ] Docker image optimization

### UI/UX Improvements
- [ ] Mobile responsive design improvements
- [ ] Dark/light theme toggle
- [ ] Sound effects and animations
- [ ] Accessibility improvements (ARIA labels, keyboard navigation)
- [ ] Internationalization (i18n) support

## 📋 Template for New Issues

When adding new issues, use this format:

```markdown
### Issue Title
- **Issue**: Brief description of the problem
- **Impact**: How it affects users/system
- **Priority**: Critical/High/Medium/Low
- **Solution**: Proposed fix or approach
- **Status**: Open/In Progress/Testing/Closed
- **Labels**: bug, enhancement, documentation, etc.
```

## 🏷️ Priority Levels

- **Critical**: Breaks core functionality, needs immediate attention
- **High**: Important issues affecting user experience
- **Medium**: Nice-to-have improvements
- **Low**: Minor enhancements or optimizations

---

**Last Updated**: October 17, 2025
**Maintainer**: @rabrie10


### King multiple jump 
- **Issue**: sometimes during kings mutiple jump the opponent pieces are not being taken
- **Impact**: wrong game play
- **Priority**: High
- **Solution**: fix game logic
- **Status**: In progress
- **Labels**: enhancement
```

**Last Updated**: October 17, 2025
**Maintainer**: @rabrie10