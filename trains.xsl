<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">

    <!-- Main template: start from root -->
    <xsl:template match="/">
        <html>
            <head>
                <title>Railway Trip Management - Project Report</title>
                <style>
                    /* Simple, clean CSS - make it yours! */
                    body {
                        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                        margin: 0;
                        padding: 20px;
                        background: #f0f2f5;
                    }
                    .container {
                        max-width: 1200px;
                        margin: 0 auto;
                    }
                    h1 {
                        color: #1a73e8;
                        text-align: center;
                        margin-bottom: 10px;
                    }
                    .student-info {
                        text-align: center;
                        color: #5f6368;
                        margin-bottom: 30px;
                        padding: 10px;
                        background: #e8f0fe;
                        border-radius: 8px;
                    }
                    .line-card {
                        background: white;
                        border-radius: 12px;
                        padding: 20px;
                        margin-bottom: 25px;
                        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
                    }
                    .line-title {
                        color: #1a73e8;
                        border-left: 4px solid #1a73e8;
                        padding-left: 15px;
                        margin-bottom: 20px;
                    }
                    .trip {
                        background: #f8f9fa;
                        border-radius: 8px;
                        padding: 15px;
                        margin-bottom: 15px;
                    }
                    .trip-code {
                        font-weight: bold;
                        font-size: 1.1em;
                        color: #e37400;
                        margin-bottom: 10px;
                    }
                    table {
                        width: 100%;
                        border-collapse: collapse;
                        margin-top: 10px;
                    }
                    th, td {
                        border: 1px solid #dadce0;
                        padding: 8px 12px;
                        text-align: left;
                    }
                    th {
                        background: #e8f0fe;
                        color: #1a73e8;
                    }
                    .note {
                        font-size: 12px;
                        color: #5f6368;
                        margin-top: 10px;
                        font-style: italic;
                    }
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>🚆 Train Trips Report</h1>
                    <div class="student-info">
                        <strong>Students: </strong>Abderrahmane Boudjellali , amine saighi , maria | 
                        <strong>Group:</strong> 1 | 
                        <strong>Module:</strong> DSS - Semi-Structured-Data
                    </div>
                    
                    <!-- Process all lines -->
                    <xsl:apply-templates select="transport/lines/line"/>
                </div>
            </body>
        </html>
    </xsl:template>

    <!-- Template for each line -->
    <xsl:template match="line">
        <div class="line-card">
            <h2 class="line-title">
                Line: <xsl:value-of select="@code"/> 
                (<xsl:value-of select="//station[@id=current()/@departure]/@name"/> 
                → 
                <xsl:value-of select="//station[@id=current()/@arrival]/@name"/>)
            </h2>
            
            <h3>Detailed List of Trips:</h3>
            
            <xsl:for-each select="trips/trip">
                <div class="trip">
                    <div class="trip-code">
                        Trip No. <xsl:value-of select="@code"/>: 
                        departure: <xsl:value-of select="//station[@id=../@departure]/@name"/> | 
                        Arrival: <xsl:value-of select="//station[@id=../@arrival]/@name"/>
                    </div>
                    
                    <table>
                        <thead>
                            <tr>
                                <th>Schedule</th>
                                <th>Train Type</th>
                                <th>Class</th>
                                <th>Price (DA)</th>
                            </tr>
                        </thead>
                        <tbody>
                            <xsl:for-each select="class">
                                 <tr>
                                    <td>
                                        <xsl:value-of select="../schedule/@departure"/> - 
                                        <xsl:value-of select="../schedule/@arrival"/>
                                    </td>
                                    <td><xsl:value-of select="../@type"/></td>
                                    <td><xsl:value-of select="@type"/></td>
                                    <td><xsl:value-of select="@price"/></td>
                                 </tr>
                            </xsl:for-each>
                        </tbody>
                    </table>
                    <div class="note">
                        Runs on: <xsl:value-of select="days"/>
                    </div>
                </div>
            </xsl:for-each>
        </div>
    </xsl:template>

</xsl:stylesheet>