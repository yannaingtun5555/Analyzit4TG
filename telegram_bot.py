from dotenv import load_dotenv
load_dotenv()

import os
import io
import tempfile
from pathlib import Path
from contextlib import redirect_stdout
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters


from Analyzit import cleaner, analyzer, visualizer, reporter, filter as az_filter

BOT_TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context):
    await update.message.reply_text(
        "🤖 *Analyzit Bot - Data Analysis Toolkit*\n\n"
        "Send me a dataset (CSV, Excel, JSON) first, then use:\n\n"
        "📊 `/analyze` - Dataset statistics\n"
        "🧹 `/clean` - Remove nulls and duplicates\n"
        "🔍 `/filter` - Filter rows (e.g., `/filter age > 30`)\n"
        "📈 `/visualize` - Generate plots\n"
        "📝 `/report` - Generate text report\n\n"
        "*Visualization Examples:*\n"
        "`/visualize hist age`\n"
        "`/visualize bar department`\n"
        "`/visualize scatter age salary`\n"
        "`/visualize line date sales`\n"
        "`/visualize box salary`\n\n"
        "*Filter Examples:*\n"
        "`/filter age > 30`\n"
        "`/filter city == 'Yangon'`\n"
        "`/filter salary >= 50000`",
        parse_mode='Markdown'
    )

async def handle_file(update: Update, context):
    """Store uploaded file for later commands"""
    file = await update.message.document.get_file()
    
    # Get original filename with proper extension
    original_filename = update.message.document.file_name
    suffix = Path(original_filename).suffix
    
    # Save temporarily with correct extension
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        await file.download_to_drive(tmp.name)
        context.user_data['current_file'] = tmp.name
        context.user_data['filename'] = original_filename  # ✅ FIXED: Store filename
    
    await update.message.reply_text(
        f"✅ File ready: `{original_filename}`\n\n"
        f"Use `/analyze` to see statistics",
        parse_mode='Markdown'
    )

async def analyze_command(update: Update, context):
    """Use Analyzit's analyzer module - captures stdout since function prints"""
    file_path = context.user_data.get('current_file')
    if not file_path:
        await update.message.reply_text("Please send a dataset file first")
        return
    
    await update.message.reply_text("📊 Analyzing dataset...")
    
    # ✅ FIXED: Capture stdout since analyze_dataset prints
    f = io.StringIO()
    with redirect_stdout(f):
        analyzer.analyze_dataset(file_path)
    
    analysis_output = f.getvalue()
    filename = context.user_data.get('filename', Path(file_path).name)
    
    if len(analysis_output) > 4000:
        await update.message.reply_document(
            document=analysis_output.encode(),
            filename=f"{filename}_analysis.txt",
            caption="📊 Full analysis results"
        )
    else:
        await update.message.reply_text(
            f"📊 *Analysis Results for {filename}*\n\n```\n{analysis_output}\n```",
            parse_mode='Markdown'
        )

async def clean_command(update: Update, context):
    """Use Analyzit's cleaner module - captures stdout since function prints"""
    file_path = context.user_data.get('current_file')
    if not file_path:
        await update.message.reply_text("Please send a dataset first")
        return
    
    await update.message.reply_text("🧹 Cleaning dataset...")
    
    # Create cleaned file path
    original_filename = context.user_data.get('filename', 'data.csv')
    name_parts = Path(original_filename).stem
    extension = Path(original_filename).suffix
    cleaned_filename = f"{name_parts}_cleaned{extension}"
    cleaned_path = str(Path(file_path).parent / cleaned_filename)
    
    # ✅ FIXED: Capture stdout since clean_dataset prints
    f = io.StringIO()
    with redirect_stdout(f):
        cleaner.clean_dataset(
            file_path=file_path,
            output_path=cleaned_path,
            drop_nulls=True,
            drop_duplicates=True
        )
    
    cleaning_stats = f.getvalue()
    
    # Check if file was created
    if Path(cleaned_path).exists():
        with open(cleaned_path, 'rb') as cleaned_file:
            await update.message.reply_document(
                document=cleaned_file,
                filename=cleaned_filename,
                caption=f"✅ Cleaning complete!\n\n{cleaning_stats}"
            )
        
        # Update context with cleaned file
        context.user_data['current_file'] = cleaned_path
        context.user_data['filename'] = cleaned_filename
    else:
        await update.message.reply_text(f"❌ Cleaning failed.\n\n{cleaning_stats}")

async def filter_command(update: Update, context):
    """Use Analyzit's filter module with query"""
    file_path = context.user_data.get('current_file')
    if not file_path:
        await update.message.reply_text("Please send a dataset first")
        return
    
    if not context.args:
        await update.message.reply_text(
            "📝 *Filter Examples:*\n"
            "`/filter age > 30`\n"
            "`/filter city == 'Yangon'`\n"
            "`/filter salary >= 50000 and age < 40`\n\n"
            "_Use pandas query syntax_",
            parse_mode='Markdown'
        )
        return
    
    await update.message.reply_text("🔍 Filtering dataset...")
    
    query = ' '.join(context.args)
    
    # Create filtered file path
    original_filename = context.user_data.get('filename', 'data.csv')
    name_parts = Path(original_filename).stem
    extension = Path(original_filename).suffix
    filtered_filename = f"{name_parts}_filtered{extension}"
    filtered_path = str(Path(file_path).parent / filtered_filename)
    
    # Capture stdout
    f = io.StringIO()
    with redirect_stdout(f):
        az_filter.filter_dataset(
            file_path=file_path,
            output_path=filtered_path,
            query=query,
            column=None,
            value=None,
            contains=False
        )
    
    filter_stats = f.getvalue()
    
    # Check if file was created
    if Path(filtered_path).exists() and Path(filtered_path).stat().st_size > 0:
        with open(filtered_path, 'rb') as filtered_file:
            await update.message.reply_document(
                document=filtered_file,
                filename=filtered_filename,
                caption=f"✅ Filter complete!\n\nQuery: `{query}`\n\n{filter_stats}",
                parse_mode='Markdown'
            )
        
        # Update context with filtered file
        context.user_data['current_file'] = filtered_path
        context.user_data['filename'] = filtered_filename
    else:
        await update.message.reply_text(
            f"❌ Filter returned no results.\n\nQuery: `{query}`\n\n{filter_stats}",
            parse_mode='Markdown'
        )

async def visualize_command(update: Update, context):
    """Use Analyzit's visualizer module"""
    file_path = context.user_data.get('current_file')
    if not file_path:
        await update.message.reply_text("Please send a dataset first")
        return
    
    if len(context.args) < 2:
        await update.message.reply_text(
            "📊 *Visualization Examples:*\n"
            "`/visualize hist age`\n"
            "`/visualize bar department`\n"
            "`/visualize scatter age salary`\n"
            "`/visualize line date sales`\n"
            "`/visualize box salary`\n\n"
            "*Supported types:* hist, bar, line, scatter, box",
            parse_mode='Markdown'
        )
        return
    
    await update.message.reply_text("📊 Generating visualization...")
    
    plot_type = context.args[0].lower()
    x_column = context.args[1] if len(context.args) > 1 else None
    y_column = context.args[2] if len(context.args) > 2 else None
    
    # Validate plot type
    valid_plots = ['hist', 'bar', 'line', 'scatter', 'box']
    if plot_type not in valid_plots:
        await update.message.reply_text(
            f"❌ Invalid plot type: {plot_type}\n"
            f"Supported types: {', '.join(valid_plots)}"
        )
        return
    
    # Create output path for the plot
    output_image = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    output_path = output_image.name
    
    # Capture stdout
    f = io.StringIO()
    
    try:
        with redirect_stdout(f):
            visualizer.visualize_dataset(
                file_path=file_path,
                plot_type=plot_type,
                x_column=x_column,
                y_column=y_column,
                output_path=output_path
            )
        
        # Check if file was created
        if Path(output_path).exists() and Path(output_path).stat().st_size > 0:
            viz_output = f.getvalue()
            
            # Build caption
            caption = f"✅ *{plot_type.title()} Plot*\n"
            caption += f"📁 File: `{context.user_data.get('filename', 'dataset')}`\n"
            if x_column:
                caption += f"📊 X: `{x_column}`\n"
            if y_column:
                caption += f"📈 Y: `{y_column}`\n"
            if viz_output.strip():
                caption += f"\n```\n{viz_output.strip()}\n```"
            
            with open(output_path, 'rb') as img_file:
                await update.message.reply_photo(
                    photo=img_file,
                    caption=caption,
                    parse_mode='Markdown'
                )
        else:
            await update.message.reply_text(f"❌ Failed to generate {plot_type} plot.\n\n{f.getvalue()}")
    
    except ValueError as e:
        await update.message.reply_text(f"❌ Invalid input:\n\n```\n{str(e)}\n```", parse_mode='Markdown')
    except Exception as e:
        await update.message.reply_text(f"❌ Error: `{str(e)}`", parse_mode='Markdown')
    finally:
        # Clean up temp file
        if Path(output_path).exists():
            Path(output_path).unlink()

async def report_command(update: Update, context):
    """Use Analyzit's reporter module - captures stdout since function prints"""
    file_path = context.user_data.get('current_file')
    if not file_path:
        await update.message.reply_text("Please send a dataset first")
        return
    
    await update.message.reply_text("📝 Generating report...")
    
    # Create report file path
    original_filename = context.user_data.get('filename', 'dataset')
    name_parts = Path(original_filename).stem
    report_filename = f"{name_parts}_report.txt"
    report_path = str(Path(file_path).parent / report_filename)
    
    # Capture stdout
    f = io.StringIO()
    
    try:
        with redirect_stdout(f):
            reporter.generate_report(
                file_path=file_path,
                output_path=report_path
            )
        
        # Check if report was created
        if Path(report_path).exists() and Path(report_path).stat().st_size > 0:
            # Read the report
            with open(report_path, 'r', encoding='utf-8') as report_file:
                report_content = report_file.read()
            
            # Check if user wants inline view
            if '--inline' in context.args and len(report_content) < 4000:
                await update.message.reply_text(
                    f"📋 *Report for {original_filename}*\n\n```\n{report_content}\n```",
                    parse_mode='Markdown'
                )
            else:
                # Send as document
                with open(report_path, 'rb') as report_file:
                    await update.message.reply_document(
                        document=report_file,
                        filename=report_filename,
                        caption=f"✅ *Report Generated*\n\n"
                               f"📊 Dataset: `{original_filename}`\n"
                               f"📦 Size: {len(report_content):,} characters\n\n"
                               f"{f.getvalue()}",
                        parse_mode='Markdown'
                    )
        else:
            await update.message.reply_text(f"❌ Failed to generate report.\n\n{f.getvalue()}")
    
    except Exception as e:
        await update.message.reply_text(
            f"❌ Error generating report:\n\n```\n{str(e)}\n```",
            parse_mode='Markdown'
        )

def main():
    from telegram.request import HTTPXRequest
    
    # Create a custom request with longer timeouts
    request = HTTPXRequest(
        connect_timeout=60.0,    # Timeout for establishing connection
        read_timeout=60.0,       # Timeout for receiving data
        write_timeout=60.0,      # Timeout for sending data
        pool_timeout=60.0,       # Timeout for getting connection from pool
    )
    
    # Build the application with custom request
    app = (Application.builder()
           .token(BOT_TOKEN)
           .request(request)
           .build())
    
    # Add all handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("analyze", analyze_command))
    app.add_handler(CommandHandler("clean", clean_command))
    app.add_handler(CommandHandler("filter", filter_command))
    app.add_handler(CommandHandler("visualize", visualize_command))
    app.add_handler(CommandHandler("report", report_command))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
    
    print("🤖 Analyzit Bot is running...")
    print("Commands: /start, /analyze, /clean, /filter, /visualize, /report")
    
    # Run polling with custom settings
    app.run_polling(
        poll_interval=1.0,          # How often to check for updates (seconds)
        timeout=60,                 # Long polling timeout
        bootstrap_retries=5,        # Number of retries on startup
        drop_pending_updates=True   # Ignore old updates from when bot was offline
    )

if __name__ == "__main__":
    main()