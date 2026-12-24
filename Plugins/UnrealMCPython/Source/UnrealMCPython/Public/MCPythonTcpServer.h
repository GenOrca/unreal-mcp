// Copyright (c) 2025 GenOrca (by zenoengine). All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Containers/Queue.h"
#include "Containers/Ticker.h"
#include "Interfaces/IPv4/IPv4Endpoint.h"
#include <memory>
#include "Misc/OutputDeviceRedirector.h"

class FTcpListener;
class FSocket;

class FPythonLogCapture : public FOutputDevice
{
public:
	FPythonLogCapture() : FOutputDevice() {}

	virtual void Serialize(const TCHAR* InData, ELogVerbosity::Type Verbosity, const FName& Category) override
	{
		if (Category == FName("LogPython"))
		{
			CapturedLogs.Append(InData);
			CapturedLogs.Append(TEXT("\n"));
		}
	}

	void Clear() { CapturedLogs.Empty(); }
	FString GetLogs() const { return CapturedLogs; }

private:
	FString CapturedLogs;
};

using FNativeCommandHandler = TFunction<void(TSharedPtr<FJsonObject> JsonObj, FSocket* ClientSocket)>;

/** A fully received request waiting for its turn on the game thread. */
struct FMCPythonPendingRequest
{
	FString Data;
	FSocket* ClientSocket = nullptr;
	FIPv4Endpoint ClientEndpoint;
};

class FMCPythonTcpServer
{
public:
	FMCPythonTcpServer();
	~FMCPythonTcpServer();

	bool Start(const FString& InIP, uint16 InPort);
	void Stop();

private:
	TSharedPtr<FTcpListener> TcpListener;
	FSocket* ListenSocket = nullptr;
	bool bShouldRun = false;
	FPythonLogCapture LogCapture;
	TMap<FString, FNativeCommandHandler> NativeHandlers;

	// Filled by the socket workers, drained by the core ticker. Shared so a worker that
	// outlives the server never touches a dangling pointer.
	using FRequestQueue = TQueue<FMCPythonPendingRequest, EQueueMode::Mpsc>;
	TSharedRef<FRequestQueue, ESPMode::ThreadSafe> PendingRequests = MakeShared<FRequestQueue, ESPMode::ThreadSafe>();
	FTSTicker::FDelegateHandle TickerHandle;

	bool ProcessNextRequest(float DeltaTime);

	void RegisterNativeHandlers();
	bool HandleIncomingConnection(FSocket* ClientSocket, const FIPv4Endpoint& ClientEndpoint);
	void ProcessDataOnGameThread(const FString& Data, FSocket* ClientSocket, const FIPv4Endpoint& ClientEndpoint);
	void SendJsonResponse(TSharedPtr<FJsonObject> ResponseJson, FSocket* ClientSocket, bool bCloseSocket = true);

	// Native command handlers
	void HandleLiveCodingCompile(TSharedPtr<FJsonObject> JsonObj, FSocket* ClientSocket);
};