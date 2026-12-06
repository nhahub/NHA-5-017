-- Fake Price Radar: database schema (SQL Server, schema only, no data)
CREATE DATABASE [AmazonEgPrices];
GO
USE [AmazonEgPrices]
GO
SET QUOTED_IDENTIFIER ON
GO
/****** Object:  Table [dbo].[PriceSnapshots]    Script Date: 12/6/2026 2:58:40 PM ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[PriceSnapshots](
	[Id] [bigint] IDENTITY(1,1) NOT NULL,
	[SnapshotDate] [date] NOT NULL,
	[ASIN] [nvarchar](20) NOT NULL,
	[Title] [nvarchar](500) NULL,
	[Price] [decimal](12, 2) NOT NULL,
	[OldPrice] [decimal](12, 2) NULL,
	[DiscountPct] [decimal](6, 2) NULL,
	[Currency] [nvarchar](5) NOT NULL,
	[Keyword] [nvarchar](100) NULL,
	[Page] [int] NULL,
	[Position] [int] NULL,
	[CollectedAt] [datetime2](7) NOT NULL,
	[SellerID] [int] NULL,
	[SellerNameObserved] [nvarchar](300) NULL,
	[Source] [nvarchar](20) NOT NULL,
	[SellerStatus] [nvarchar](30) NULL,
	[SellerKey]  AS (isnull([SellerID],(0))) PERSISTED NOT NULL,
 CONSTRAINT [PK_PriceSnapshots] PRIMARY KEY CLUSTERED 
(
	[Id] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
SET QUOTED_IDENTIFIER ON
GO
SET QUOTED_IDENTIFIER ON
GO
/****** Object:  Table [dbo].[Sellers]    Script Date: 12/6/2026 2:58:40 PM ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
CREATE TABLE [dbo].[Sellers](
	[SellerID] [int] IDENTITY(1,1) NOT NULL,
	[SellerName] [nvarchar](300) NOT NULL,
	[NormalizedSellerName] [nvarchar](300) NULL,
	[ExternalSellerID] [nvarchar](200) NULL,
	[FirstSeenDate] [date] NOT NULL,
	[LastSeenDate] [date] NOT NULL,
	[CreatedAt] [datetime2](0) NOT NULL,
	[UpdatedAt] [datetime2](0) NULL,
	[SellerIdentityType] [nvarchar](30) NULL,
	[IsIdentityVerified] [bit] NOT NULL,
	[NeedsReview] [bit] NOT NULL,
	[ReviewNote] [nvarchar](500) NULL,
 CONSTRAINT [PK_Sellers] PRIMARY KEY CLUSTERED 
(
	[SellerID] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO
SET ANSI_PADDING ON
GO
SET ANSI_PADDING ON
GO
/****** Object:  Index [IX_PriceSnapshots_ASIN_Date_Seller]    Script Date: 12/6/2026 2:58:40 PM ******/
CREATE NONCLUSTERED INDEX [IX_PriceSnapshots_ASIN_Date_Seller] ON [dbo].[PriceSnapshots]
(
	[ASIN] ASC,
	[SnapshotDate] ASC,
	[SellerID] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, SORT_IN_TEMPDB = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
GO
SET ANSI_PADDING ON
GO
/****** Object:  Index [IX_PriceSnapshots_ASIN_Seller_Date]    Script Date: 12/6/2026 2:58:40 PM ******/
CREATE NONCLUSTERED INDEX [IX_PriceSnapshots_ASIN_Seller_Date] ON [dbo].[PriceSnapshots]
(
	[ASIN] ASC,
	[SellerID] ASC,
	[SnapshotDate] ASC
)
INCLUDE([Price],[OldPrice],[DiscountPct],[Currency],[SellerNameObserved]) WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, SORT_IN_TEMPDB = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
GO
SET ANSI_PADDING ON
GO
/****** Object:  Index [IX_PriceSnapshots_Date_ASIN]    Script Date: 12/6/2026 2:58:40 PM ******/
CREATE NONCLUSTERED INDEX [IX_PriceSnapshots_Date_ASIN] ON [dbo].[PriceSnapshots]
(
	[SnapshotDate] ASC,
	[ASIN] ASC
)
INCLUDE([SellerID],[Price],[Currency]) WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, SORT_IN_TEMPDB = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
GO
/****** Object:  Index [IX_PriceSnapshots_Seller_Date]    Script Date: 12/6/2026 2:58:40 PM ******/
CREATE NONCLUSTERED INDEX [IX_PriceSnapshots_Seller_Date] ON [dbo].[PriceSnapshots]
(
	[SellerID] ASC,
	[SnapshotDate] ASC
)
INCLUDE([ASIN],[Price],[Currency]) 
WHERE ([SellerID] IS NOT NULL)
WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, SORT_IN_TEMPDB = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
GO
SET ARITHABORT ON
SET CONCAT_NULL_YIELDS_NULL ON
SET QUOTED_IDENTIFIER ON
SET ANSI_NULLS ON
SET ANSI_PADDING ON
SET ANSI_WARNINGS ON
SET NUMERIC_ROUNDABORT OFF
GO
/****** Object:  Index [UX_PriceSnapshots_DailyOffer]    Script Date: 12/6/2026 2:58:40 PM ******/
CREATE UNIQUE NONCLUSTERED INDEX [UX_PriceSnapshots_DailyOffer] ON [dbo].[PriceSnapshots]
(
	[SnapshotDate] ASC,
	[ASIN] ASC,
	[SellerKey] ASC,
	[Currency] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
GO
SET ANSI_PADDING ON
GO
/****** Object:  Index [IX_Sellers_NormalizedName]    Script Date: 12/6/2026 2:58:40 PM ******/
CREATE NONCLUSTERED INDEX [IX_Sellers_NormalizedName] ON [dbo].[Sellers]
(
	[NormalizedSellerName] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, SORT_IN_TEMPDB = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
GO
SET ANSI_PADDING ON
GO
/****** Object:  Index [UX_Sellers_ExternalSellerID]    Script Date: 12/6/2026 2:58:40 PM ******/
CREATE UNIQUE NONCLUSTERED INDEX [UX_Sellers_ExternalSellerID] ON [dbo].[Sellers]
(
	[ExternalSellerID] ASC
)
WHERE ([ExternalSellerID] IS NOT NULL)
WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, SORT_IN_TEMPDB = OFF, IGNORE_DUP_KEY = OFF, DROP_EXISTING = OFF, ONLINE = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
GO
ALTER TABLE [dbo].[PriceSnapshots] ADD  CONSTRAINT [DF_PriceSnapshots_Currency]  DEFAULT ('EGP') FOR [Currency]
GO
ALTER TABLE [dbo].[PriceSnapshots] ADD  CONSTRAINT [DF_PriceSnapshots_CollectedAt]  DEFAULT (sysdatetime()) FOR [CollectedAt]
GO
ALTER TABLE [dbo].[PriceSnapshots] ADD  CONSTRAINT [DF_PriceSnapshots_Source]  DEFAULT (N'API') FOR [Source]
GO
ALTER TABLE [dbo].[Sellers] ADD  CONSTRAINT [DF_Sellers_CreatedAt]  DEFAULT (sysutcdatetime()) FOR [CreatedAt]
GO
ALTER TABLE [dbo].[Sellers] ADD  CONSTRAINT [DF_Sellers_IsIdentityVerified]  DEFAULT ((0)) FOR [IsIdentityVerified]
GO
ALTER TABLE [dbo].[Sellers] ADD  CONSTRAINT [DF_Sellers_NeedsReview]  DEFAULT ((0)) FOR [NeedsReview]
GO
ALTER TABLE [dbo].[PriceSnapshots]  WITH CHECK ADD  CONSTRAINT [FK_PriceSnapshots_Sellers] FOREIGN KEY([SellerID])
REFERENCES [dbo].[Sellers] ([SellerID])
GO
ALTER TABLE [dbo].[PriceSnapshots] CHECK CONSTRAINT [FK_PriceSnapshots_Sellers]
GO
