package com.neobank.security;

import java.util.concurrent.atomic.AtomicInteger;

import org.springframework.stereotype.Component;

import jakarta.servlet.http.HttpSessionEvent;
import jakarta.servlet.http.HttpSessionListener;

@Component
public class SessionListener implements HttpSessionListener {

	private static final AtomicInteger activeSessions = new AtomicInteger(0);

	@Override
	public void sessionCreated(HttpSessionEvent se) {
		activeSessions.incrementAndGet();
	}

	@Override
	public void sessionDestroyed(HttpSessionEvent se) {
		activeSessions.decrementAndGet();
		if (activeSessions.get() < 0) {
			activeSessions.set(0);
		}
	}

	public static int getActiveSessions() {
		return activeSessions.get();
	}
}
