SHELL := /bin/bash

.PHONY: help clean-node-modules clean-nm

# 直接执行 make 即可一键清理
.DEFAULT_GOAL := clean-node-modules

help:
	@echo "可用命令:"
	@echo "  make                      一键清理当前项目下所有 node_modules 目录"
	@echo "  make clean-node-modules   同上（显式写法）"
	@echo "  make clean-nm             同上（简写）"
	@echo "  make help                 显示本帮助"

clean-node-modules:
	@echo "正在查找 node_modules 目录..."
	@count=0; \
	failed=0; \
	while IFS= read -r -d '' dir; do \
		count=$$((count + 1)); \
		echo "删除 $$dir"; \
		rm -rf "$$dir" || failed=1; \
	done < <(find . -type d -name node_modules -prune -print0 2>/dev/null); \
	if [ $$count -eq 0 ]; then \
		echo "未找到 node_modules 目录，无需清理"; \
	elif [ $$failed -eq 1 ]; then \
		echo "共 $$count 个目录，部分删除失败（可能是权限问题），可执行: sudo make clean-node-modules"; \
		exit 1; \
	else \
		echo "共 $$count 个目录，已全部清理"; \
	fi

clean-nm: clean-node-modules